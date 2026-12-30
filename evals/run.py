"""Run from the repository root with python -m evals.run. No AI without --live."""

import argparse
import asyncio
import json
import logging
import math
import re
from collections import Counter
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path
from statistics import median
from time import perf_counter
from unittest.mock import patch

import httpx

from api.main import app
from api.schemas.canonical import CanonicalAnalysisResponse
from src.config.settings import get_settings
from src.services.analysis import engine

from . import holdout
from .dataset import AI_IDS, CASES, VERSION

ROOT = Path(__file__).resolve().parents[1]
TOPICS = {
    "roles": "user roles",
    "audience": "target audience",
    "features": "visitor actions",
    "core": "core deliverables",
    "budget": "budget|cost",
    "schedule": "delivery date|deadline|timeline",
    "pages": "site structure|pages",
    "data": "data source",
    "format": "format",
    "responsibility": "responsibilit",
    "acceptance": "acceptance|sign.off",
    "owner": "owner",
    "platform": "platform",
}


def score(case, result, verbose=False):
    facts = case["facts"]
    text = case["text"]
    rows = [r for r in result.requirements if r.provenance == "source"]
    count = Counter(
        invalid=0,
        unsupported=0,
        unmatched_confirmed=0,
        expected=len(facts),
        predicted=len(rows),
        gaps=len(case["gaps"]),
        questions=len(result.clarification_questions),
        checklist=len(result.deliverables_checklist),
        conflicts=len(case["conflicts"]),
    )
    matches = {}
    correct = set()
    notes = []
    for r in sorted(rows, key=lambda x: len(x.source_quote)):
        a, b = r.start_offset, r.end_offset
        count["quotes"] += int(r.source_quote in text)
        valid = text[a:b] == r.source_quote
        count["offsets"] += int(valid)
        ids = [
            i
            for i, f in enumerate(facts)
            if a <= f["anchor"][0] and f["anchor"][1] <= b
        ]
        confirmed = r.status == "confirmed"
        count["confirmed"] += int(confirmed)
        if not valid or len(ids) != 1 or ids[0] in matches.values():
            notes.append("manual: " + r.statement)
            count["manual"] += 1
            count["unmatched_confirmed"] += int(confirmed)
            continue
        i = ids[0]
        matches[r.id] = i
        f = facts[i]
        count["aligned"] += 1
        count["scope"] += int(f["scope"] == r.scope_qualifier)
        if (
            f["scope"] == r.scope_qualifier
            and f["status"] == r.status
            and r.statement == r.source_quote
        ):
            correct.add(r.id)
        else:
            notes.append("classification: " + r.statement)
            count["unsupported"] += int(confirmed)
    for modality in ("excluded", "conditional", "optional"):
        count[modality] = sum(f["scope"] == modality for f in facts)
        count[modality + "_correct"] = sum(
            facts[matches[rid]]["scope"] == modality for rid in correct
        )
    count["tp"] = len(correct)
    for i, f in enumerate(facts):
        if i not in matches.values():
            notes.append("miss: " + f["quote"])
    expected = set(case["conflicts"])
    for c in result.conflicts:
        for a, b in combinations(c.requirement_ids, 2):
            count["flagged"] += 1
            key = tuple(sorted([matches.get(a, -1), matches.get(b, -1)]))
            if key in expected:
                count["detected"] += 1
                expected.remove(key)
    found = set()
    asked = set()
    prompted = {
        rid for q in result.clarification_questions for rid in q.requirement_ids
    }
    relevant = {rid for rid, i in matches.items() if facts[i]["status"] == "unclear"}
    for row in result.requirements:
        if row.status != "missing":
            continue
        for topic in case["gaps"]:
            if re.search(TOPICS[topic], row.statement, re.IGNORECASE):
                found.add(topic)
                if row.id in prompted:
                    asked.add(topic)
                relevant.add(row.id)
    count["asked_gaps"] = len(asked)
    count["covered"] = len(found)
    count["relevant"] = sum(
        bool(set(q.requirement_ids) & relevant) and q.question.endswith("?")
        for q in result.clarification_questions
    )
    for rid in result.deliverables_checklist:
        if (
            rid not in correct
            or facts[matches[rid]]["scope"] != "required"
            or facts[matches[rid]]["status"] != "confirmed"
        ):
            count["invalid"] += 1
    if verbose:
        print(
            " | ".join(notes),
            "gaps",
            sorted(set(case["gaps"]) - found),
            "missed conflicts",
            sorted(expected),
        )
    return count


def aggregate(records):
    totals = Counter()
    for r in records:
        totals.update(r["counts"])

    def rate(n, d):
        return round(100 * n / d, 2) if d else None

    t = totals
    pairs = {
        "precision": ("tp", "predicted"),
        "recall": ("tp", "expected"),
        "quote": ("quotes", "predicted"),
        "offset": ("offsets", "predicted"),
        "aligned_offset": ("aligned", "predicted"),
        "unsupported_rate": ("unsupported", "confirmed"),
        "qualifier": ("scope", "aligned"),
        "conflict_precision": ("detected", "flagged"),
        "conflict_recall": ("detected", "conflicts"),
        "missing": ("covered", "gaps"),
        "gap_questions": ("asked_gaps", "gaps"),
        "relevance": ("relevant", "questions"),
    }
    rates = {k: rate(t[n], t[d]) for k, (n, d) in pairs.items()}
    rates["f1"] = rate(2 * t["tp"], t["predicted"] + t["expected"])
    times = sorted(r["ms"] for r in records)
    return {
        "n": len(times),
        "modes": dict(Counter(r["mode"] for r in records)),
        "counts": dict(t),
        "percent": rates,
        "median_ms": round(median(times), 2),
        "p95_ms": times[math.ceil(0.95 * len(times)) - 1],
    }


def write_results(output, *, unseen: bool, root: Path = ROOT):
    """Publish only rules aggregates, preserving the original benchmark cohorts."""
    canonical = root / "evals/results.json"
    frontend = root / "frontend/lib/evaluation-results.json"
    saved = json.loads(canonical.read_bytes())
    key = output.get("cohort") or ("releaseReplay" if unseen else "releaseDevelopment")
    if key == "locked" and key in saved:
        raise ValueError(
            "First locked results are immutable. Replay without --write-results."
        )
    saved[key] = {
        "version": output["version"],
        "date": output["date"],
        "previously_inspected": key != "locked",
        **output["total"],
    }
    content = (json.dumps(saved, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    canonical.write_bytes(content)
    frontend.write_bytes(content)


async def evaluate(live, verbose, paired, unseen=False, cohort=None):
    cases = holdout.CASES if unseen else CASES
    version = holdout.VERSION if unseen else VERSION
    if cohort == "audit":
        from . import audit

        cases, version = audit.CASES, audit.VERSION
    if cohort in {"locked", "lockedReplay"}:
        from . import locked

        cases, version = locked.CASES, locked.VERSION
    settings = get_settings()
    if live and (
        not settings.groq_api_key.startswith("gsk_")
        or not re.fullmatch(r"[a-zA-Z0-9./_-]{1,80}", settings.groq_model)
        or settings.groq_model.startswith("gsk_")
    ):
        raise SystemExit("Live evaluation unavailable. Check server configuration.")
    records = []
    failures = []
    original = engine.model_candidates

    async def observed(*args):
        try:
            return await original(*args)
        except Exception as e:
            failures.append(
                {"type": type(e).__name__, "status": getattr(e, "status_code", None)}
            )
            raise

    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://local"
    ) as client:
        for i in AI_IDS if live else range(1, len(cases) + 1):
            case = cases[i - 1]
            with patch.object(engine, "model_candidates", observed):
                start = perf_counter()
                response = await client.post(
                    "/api/v2/analyze",
                    json={
                        "client_message": case["text"],
                        "project_category": case["category"],
                        "ai_consent": live,
                    },
                )
                elapsed = round((perf_counter() - start) * 1000, 3)
            response.raise_for_status()
            result = CanonicalAnalysisResponse.model_validate(response.json())
            if verbose:
                print(i, end=" ")
            records.append(
                {
                    "id": i,
                    "mode": result.processing_mode,
                    "ms": elapsed,
                    "counts": dict(score(case, result, verbose)),
                }
            )
            if failures:
                break
            if live:
                await asyncio.sleep(2)
    output = {
        "version": version,
        "cohort": cohort,
        "date": datetime.now(UTC).date().isoformat(),
        "model": settings.groq_model if live else None,
        "failures": failures,
        "records": records,
        "total": aggregate(records),
    }
    if unseen:
        output["evaluation"] = "Post-correction on previously inspected holdout"
        output["previously_inspected"] = True
    if live:
        success = [r for r in records if r["mode"] == "ai_assisted"]
        if success:
            output["accepted"] = aggregate(success)
    if paired:
        saved = json.loads(Path(__file__).with_name("results.json").read_text())
        if saved["version"] != VERSION:
            raise SystemExit("Dataset version differs from the saved comparison.")
        output["paired"] = aggregate(
            [r for r in records if r["id"] in saved["attempted"]]
        )
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--holdout", action="store_true")
    mode.add_argument("--cohort", choices=["audit", "locked", "lockedReplay"])
    mode.add_argument("--live", action="store_true")
    mode.add_argument(
        "--paired",
        action="store_true",
        help="Also score rules on the saved opt-in cohort",
    )
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument(
        "--write-results",
        action="store_true",
        help="Update the current rules aggregate in both published JSON files",
    )
    args = parser.parse_args()
    if args.write_results and args.live:
        parser.error("--write-results is only available for rules evaluations")
    logging.disable(logging.CRITICAL)
    result = asyncio.run(
        evaluate(args.live, args.verbose, args.paired, args.holdout, args.cohort)
    )
    if args.write_results:
        write_results(result, unseen=args.holdout)
    print(json.dumps(result, indent=2))
