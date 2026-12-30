import unittest
from unittest.mock import patch

from fastapi import HTTPException
from pydantic import ValidationError

from api.analysis_mapping import map_candidates
from api.routes.analysis import analyze_request
from api.schemas.analysis import (
    AnalysisRequest,
    AnalysisResponse,
    CanonicalAnalysisRequest,
)
from api.schemas.canonical import CanonicalAnalysisResponse, Requirement
from src.agents.models.structure.analyser import Requirements
from src.config.settings import Settings

SOURCE = " 🚀\r\nCafé "
SUMMARY = {"category": "other", "title": "Demo", "description": "Sample"}
ITEM = {
    "id": "r1",
    "category": "functional",
    "status": "confirmed",
    "statement": "Café",
    "source_quote": "Café",
    "start_offset": 4,
    "end_offset": 8,
    "priority": "high",
    "scope_qualifier": "required",
    "clarification_question": None,
    "provenance": "source",
}
RESULT = {
    "analysis_id": "a1",
    "original_text": SOURCE,
    "processing_mode": "rules",
    "project_summary": SUMMARY,
    "requirements": [ITEM],
    "conflicts": [],
    "clarification_questions": [],
    "deliverables_checklist": ["r1"],
    "draft_brief": "Café",
    "warnings": [],
    "elapsed_ms": 0.1,
}


class RequestTests(unittest.TestCase):
    def test_invalid_messages(self):
        for text in ("", " \t\n", "x" * 20001, 12, None):
            with (
                self.subTest(length=len(str(text))),
                self.assertRaises(ValidationError),
            ):
                AnalysisRequest(client_message=text)
        self.assertEqual(
            len(AnalysisRequest(client_message="x" * 20000).client_message), 20000
        )

    def test_exact_source_and_consent(self):
        for cls in (AnalysisRequest, CanonicalAnalysisRequest):
            request = cls(client_message=SOURCE)
            self.assertEqual(request.client_message, SOURCE)
            self.assertIs(request.ai_consent, False)
            self.assertTrue(cls(client_message=SOURCE, ai_consent=True).ai_consent)
            for invalid in (1, "true", None):
                with self.assertRaises(ValidationError):
                    cls(client_message=SOURCE, ai_consent=invalid)

    def test_v1_compatibility(self):
        request = AnalysisRequest(client_message=SOURCE, session_id="session")
        self.assertEqual(request.session_id, "session")
        with self.assertRaises(ValidationError):
            CanonicalAnalysisRequest.model_validate(request.model_dump())
        legacy = AnalysisResponse(
            analysis_id="a",
            session_id="session",
            elapsed_ms=1,
            project_summary=SUMMARY,
            requirements={},
            clarification_questions=[],
        )
        self.assertEqual(legacy.requirements.uncertain, [])

    def test_request_fields(self):
        for payload in (
            {"request_text": SOURCE},
            {"client_message": SOURCE, "project_category": "x" * 101},
        ):
            with self.assertRaises(ValidationError):
                CanonicalAnalysisRequest.model_validate(payload)

    def test_settings_validation(self):
        with self.assertRaises(ValidationError):
            Settings(_env_file=None, db_pool_max_size=0)


class ConsentTests(unittest.IsolatedAsyncioTestCase):
    async def test_legacy_route_does_not_start_graph_without_consent(self):
        with patch("api.routes.analysis.get_analysis_graph") as graph:
            with self.assertRaises(HTTPException) as error:
                await analyze_request(AnalysisRequest(client_message=SOURCE), db=None)
            self.assertEqual(error.exception.status_code, 409)
            graph.assert_not_called()


class ContractTests(unittest.TestCase):
    def test_canonical_round_trip(self):
        result = CanonicalAnalysisResponse(**RESULT)
        self.assertEqual(
            CanonicalAnalysisResponse.model_validate_json(result.model_dump_json()),
            result,
        )
        with self.assertRaises(ValidationError):
            CanonicalAnalysisResponse(**{**RESULT, "processing_mode": "unknown"})

    def test_unicode_offsets(self):
        self.assertEqual(SOURCE[4:8], "Café")
        for changes in (
            {"start_offset": 5, "end_offset": 9},
            {"source_quote": "fake"},
            {"end_offset": 99},
            {"start_offset": None},
            {"source_quote": ""},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValidationError):
                CanonicalAnalysisResponse(
                    **{**RESULT, "requirements": [{**ITEM, **changes}]}
                )

    def test_missing_and_human_provenance(self):
        for status, origin in (("missing", "gap"), ("confirmed", "human")):
            row = dict(ITEM, status=status, provenance=origin)
            with self.assertRaises(ValidationError):
                Requirement(**row)
            Requirement(
                **dict(row, source_quote=None, start_offset=None, end_offset=None)
            )

    def test_checklist_scope_and_references(self):
        for change in (
            {"scope_qualifier": "excluded"},
            {"scope_qualifier": "optional"},
            {"scope_qualifier": "conditional"},
            {"status": "unclear"},
            {"id": "other"},
        ):
            with self.assertRaises(ValidationError):
                CanonicalAnalysisResponse(
                    **dict(RESULT, requirements=[dict(ITEM, **change)])
                )

    def test_conflicts_and_priorities(self):
        conflict = {"requirement_ids": ["r1", "r2"], "explanation": "Disagreement"}
        pair = [dict(ITEM, id=key, status="unclear") for key in ("r1", "r2")]
        response = dict(
            RESULT, requirements=pair, conflicts=[conflict], deliverables_checklist=[]
        )
        CanonicalAnalysisResponse(**response)
        with self.assertRaises(ValidationError):
            CanonicalAnalysisResponse(**dict(response, requirements=[ITEM, pair[1]]))
        questions = [
            {"requirement_ids": ["r1"], "priority": p, "question": "Which?"}
            for p in ("low", "high")
        ]
        with self.assertRaises(ValidationError):
            CanonicalAnalysisResponse(
                **dict(response, clarification_questions=questions)
            )

    def test_adapter_never_promotes_model_claims(self):
        claim = {
            "id": "random",
            "title": "Auth",
            "requirement": "Add login",
            "evidence": "login",
        }
        raw = Requirements(
            confirmed=[claim], missing=[{"field": "budget", "reason": "unspecified"}]
        )
        first, warnings = map_candidates("No login", raw)
        self.assertFalse(warnings)
        self.assertEqual((first[0].status, first[0].statement), ("unclear", "login"))
        self.assertIsNone(first[1].source_quote)
        raw.confirmed[0].id = "new"
        self.assertEqual(first, map_candidates("No login", raw)[0])
        for text in ("Other", "login login"):
            rows, warnings = map_candidates(text, raw)
            self.assertEqual([r.status for r in rows], ["missing"])
            self.assertTrue(warnings)


class DocumentationTests(unittest.TestCase):
    def test_canonical_examples(self):
        import re
        from pathlib import Path

        contract = Path(__file__).resolve().parents[1] / "docs" / "API_CONTRACT.md"
        request, response = re.findall(
            r"```json\n(.*?)\n```", contract.read_text(encoding="utf-8"), re.DOTALL
        )
        payload = CanonicalAnalysisRequest.model_validate_json(request)
        result = CanonicalAnalysisResponse.model_validate_json(response)
        self.assertEqual(payload.client_message, result.original_text)
