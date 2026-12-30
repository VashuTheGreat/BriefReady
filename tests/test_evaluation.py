import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from api.schemas.analysis import CanonicalAnalysisRequest
from evals.dataset import AI_IDS, CASES
from evals.run import TOPICS, score, write_results
from src.services.analysis.engine import analyze


class EvaluationTests(unittest.IsolatedAsyncioTestCase):
    def test_frontend_results_match_published_results(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(
            (root / "evals/results.json").read_bytes(),
            (root / "frontend/lib/evaluation-results.json").read_bytes(),
        )

    def test_publish_updates_both_files_and_preserves_history(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "evals/results.json"
            mirror = root / "frontend/lib/evaluation-results.json"
            source.parent.mkdir()
            mirror.parent.mkdir(parents=True)
            source.write_text('{"holdout": {"n": 12}}')
            for unseen, key in [
                (False, "releaseDevelopment"),
                (True, "releaseReplay"),
            ]:
                output = {
                    "version": "test",
                    "date": "2026-12-30",
                    "total": {"n": 1},
                    "records": [],
                }
                write_results(output, unseen=unseen, root=root)
                self.assertEqual(source.read_bytes(), mirror.read_bytes())
                saved = json.loads(source.read_bytes())
                self.assertEqual(saved["holdout"], {"n": 12})
                self.assertEqual(saved[key]["n"], 1)
                self.assertNotIn("records", saved[key])

    def test_source_labels(self):
        self.assertEqual(len(CASES), 20)
        self.assertEqual(len({CASES[i - 1]["category"] for i in AI_IDS}), 8)
        for case in CASES:
            self.assertFalse(set(case["gaps"]) - TOPICS.keys())
            for fact in case["facts"]:
                self.assertEqual(
                    case["text"][fact["start"] : fact["end"]], fact["quote"]
                )
                a, b = fact["anchor"]
                self.assertTrue(fact["start"] <= a < b <= fact["end"])

    def test_ambiguous_span_requires_review(self):
        case = CASES[0]
        text = case["text"]
        row = SimpleNamespace(
            id="a",
            source_quote=text,
            start_offset=0,
            end_offset=len(text),
            statement=text,
            provenance="source",
            status="confirmed",
        )
        result = SimpleNamespace(
            requirements=[row],
            conflicts=[],
            clarification_questions=[],
            deliverables_checklist=["a"],
        )
        counts = score(case, result)
        self.assertEqual(counts["tp"], 0)
        self.assertEqual(counts["unmatched_confirmed"], 1)
        self.assertEqual(counts["invalid"], 1)

    async def test_qualifier_change_is_unsupported(self):
        case = CASES[0]
        result = await analyze(
            CanonicalAnalysisRequest(
                client_message=case["text"],
                project_category=case["category"],
                ai_consent=False,
            )
        )
        excluded = next(
            r for r in result.requirements if r.scope_qualifier == "excluded"
        )
        excluded.scope_qualifier = "required"
        result.deliverables_checklist.append(excluded.id)
        counts = score(case, result)
        self.assertEqual(counts["unsupported"], 1)
        self.assertEqual(counts["invalid"], 1)

    async def test_conflict_boundaries(self):
        for text, expected in [
            ("Build a mobile app. Android only.", 0),
            ("Print 20 posters. Print 50 posters.", 1),
        ]:
            result = await analyze(
                CanonicalAnalysisRequest(client_message=text, ai_consent=False)
            )
            self.assertEqual(len(result.conflicts), expected)

    async def test_inspected_holdout_post_correction_reproduction(self):

        from evals.holdout import CASES as unseen
        from evals.run import aggregate

        self.assertEqual(len(unseen), 12)
        self.assertEqual(len({c["category"] for c in unseen}), 8)
        self.assertTrue(
            {c["text"] for c in unseen}.isdisjoint(c["text"] for c in CASES)
        )
        records = []
        for case in unseen:
            result = await analyze(
                CanonicalAnalysisRequest(
                    client_message=case["text"],
                    project_category=case["category"],
                    ai_consent=False,
                )
            )
            self.assertEqual(result.processing_mode, "rules")
            records.append(
                {
                    "mode": result.processing_mode,
                    "ms": result.elapsed_ms,
                    "counts": score(case, result),
                }
            )
        saved = json.loads(
            (Path(__file__).parents[1] / "evals/results.json").read_text()
        )
        original = saved["holdout"]["counts"]
        self.assertEqual(
            (original["unsupported"], original["invalid"], original["tp"]), (1, 2, 45)
        )
        self.assertTrue(saved["postCorrection"]["previously_inspected"])
        measured = aggregate(records)
        self.assertEqual(measured["counts"]["invalid"], 0)
        self.assertEqual(measured["counts"]["unsupported"], 0)
        for field in ("counts", "percent", "modes"):
            self.assertEqual(measured[field], saved["releaseReplay"][field])

    async def test_answered_questions_are_suppressed(self):
        for message, category, label in [
            (
                "Build a timesheet tool. Managers must approve leave.",
                "general_software_or_internal_tool",
                "User roles",
            ),
            (
                "Write a guide for young parents.",
                "marketing_and_content_work",
                "Target audience",
            ),
            (
                "Redesign the portal in WordPress.",
                "website_and_web_application",
                "Core deliverables",
            ),
        ]:
            result = await analyze(
                CanonicalAnalysisRequest(
                    client_message=message, project_category=category, ai_consent=False
                )
            )
            self.assertNotIn(
                label,
                [r.statement for r in result.requirements if r.status == "missing"],
            )

    async def test_project_specific_questions_and_priority(self):
        result = await analyze(
            CanonicalAnalysisRequest(
                client_message="Design a logo. Include stickers if funded. A banner is optional.",
                project_category="ui_ux_or_graphic_design",
                ai_consent=False,
            )
        )
        prompts = [q.question for q in result.clarification_questions]
        self.assertLessEqual(len(prompts), 5)
        self.assertEqual(len(set(prompts)), len(prompts))
        self.assertIn("file formats", prompts[0])
        self.assertIn("verify the condition", " ".join(prompts[:3]))
        self.assertIn("budget", " ".join(prompts))
        result = await analyze(
            CanonicalAnalysisRequest(
                client_message="Design a logo. Send the PNG by Friday.",
                project_category="ui_ux_or_graphic_design",
                ai_consent=False,
            )
        )
        self.assertIn(
            "brand assets", " ".join(q.question for q in result.clarification_questions)
        )

    async def test_release_replays_preserve_locked_failures(self):
        from evals import audit, locked
        from evals.run import aggregate

        saved = json.loads(
            (Path(__file__).parents[1] / "evals/results.json").read_text()
        )
        self.assertEqual(saved["locked"]["counts"]["unsupported"], 3)
        self.assertEqual(saved["locked"]["counts"]["invalid"], 2)
        for key, cases in [
            ("releaseDevelopment", CASES),
            ("lockedReplay", locked.CASES),
            ("audit", audit.CASES),
        ]:
            self.assertTrue(saved[key]["previously_inspected"])
            self.assertEqual(len({case["category"] for case in cases}), 8)
            records = []
            for case in cases:
                result = await analyze(
                    CanonicalAnalysisRequest(
                        client_message=case["text"],
                        project_category=case["category"],
                        ai_consent=False,
                    )
                )
                records.append(
                    {
                        "mode": result.processing_mode,
                        "ms": result.elapsed_ms,
                        "counts": score(case, result),
                    }
                )
            measured = aggregate(records)
            self.assertEqual(measured["counts"], saved[key]["counts"])
            self.assertEqual(measured["counts"]["invalid"], 0)
            self.assertEqual(measured["counts"]["unsupported"], 0)

    def test_semantic_publication(self):
        saved = json.loads(
            (Path(__file__).parents[1] / "evals/results.json").read_text()
        )
        semantic = saved["semantic"]
        self.assertEqual(semantic["threshold"], 0.8)
        self.assertEqual(semantic["calls"], 12)
        self.assertEqual(len(semantic["metrics"]), 4)
        self.assertEqual(semantic["groups"]["rules"], semantic["groups"]["ai_assisted"])
        rows = [m[key] for m in semantic["metrics"] for key in semantic["groups"]]
        self.assertEqual(sorted(r["call"] for r in rows), list(range(1, 13)))
        self.assertEqual(
            sum(r["prompt"] + r["completion"] for r in rows), semantic["tokens"]
        )
        for row in rows:
            self.assertTrue(0 <= row["score"] <= 1)
            self.assertEqual(row["passed"], row["score"] >= semantic["threshold"])
            self.assertGreater(row["seconds"], 0)
            self.assertTrue(row["reason"].strip())
            self.assertNotIn("input", row)
            self.assertNotIn("output", row)

    def test_semantic_sample_coverage(self):
        from evals import audit, locked

        semantic = json.loads(
            (Path(__file__).parents[1] / "evals/results.json").read_text()
        )["semantic"]
        pools = {"A": audit.CASES, "L": locked.CASES, "D": CASES}
        ids = {key for group in semantic["groups"].values() for key in group}
        self.assertEqual(len(ids), 9)
        self.assertEqual(
            len({pools[key[0]][int(key[1:]) - 1]["category"] for key in ids}), 8
        )
