"""Bounded paired evaluation on synthetic cases. Run only with explicit consent."""

import argparse
import asyncio
import json
import logging
import re
from pathlib import Path

from api.schemas.analysis import CanonicalAnalysisRequest
from src.config.settings import get_settings
from src.services.analysis.engine import analyze

from . import audit, locked
from .dataset import CASES
from .run import score

OUTPUT = Path("evals/private/paired.json")


async def prepare():
    """Combine verified historical pairs with local synthetic challenge outputs."""
    paired = json.loads(OUTPUT.read_text())
    if paired["stopped"]:
        raise ValueError("Incomplete provider run")
    groups = {"rules": {}, "ai_assisted": {}, "challenge": {}}
    for row in paired["records"]:
        index = row["case"]
        if (
            index not in (1, 4, 8)
            or row["input"] != CASES[index - 1]["text"]
            or row["mode"] not in ("rules", "ai_assisted")
        ):
            raise ValueError("Unexpected paired case")
        groups[row["mode"]][f"D{index}"] = {
            k: row[k] for k in ("input", "output", "tasks", "conflicts")
        }
    for mode in ("rules", "ai_assisted"):
        if set(groups[mode]) != {"D1", "D4", "D8"}:
            raise ValueError("Missing paired output")
    for key, case in [
        ("A12", audit.CASES[11]),
        ("L5", locked.CASES[4]),
        ("L6", locked.CASES[5]),
        ("L7", locked.CASES[6]),
        ("L8", locked.CASES[7]),
        ("A3", audit.CASES[2]),
    ]:
        result = await analyze(
            CanonicalAnalysisRequest(
                client_message=case["text"],
                project_category=case["category"],
                ai_consent=False,
            )
        )
        if result.processing_mode != "rules":
            raise ValueError("Unexpected mode")
        groups["challenge"][key] = {
            "input": result.original_text,
            "output": result.draft_brief,
            "tasks": [
                r.statement
                for r in result.requirements
                if r.id in result.deliverables_checklist
            ],
            "conflicts": [c.explanation for c in result.conflicts],
        }
    return groups


async def run(live):
    settings = get_settings()
    if live and (
        not settings.groq_api_key.startswith("gsk_")
        or not re.fullmatch("[a-zA-Z0-9./_-]{1,80}", settings.groq_model)
        or settings.groq_model.startswith("gsk_")
    ):
        raise SystemExit("Missing or invalid provider configuration")
    records = []
    for index in (1, 4, 8):
        case = CASES[index - 1]
        for consent in [False, True] if live else [False]:
            result = await analyze(
                CanonicalAnalysisRequest(
                    client_message=case["text"],
                    project_category=case["category"],
                    ai_consent=consent,
                )
            )
            mode = result.processing_mode
            counts = score(case, result)
            code = "ok"
            if mode == "rules_fallback":
                reason = re.search(r"\(([a-z_]+)\)", result.warnings[-1])
                code = reason[1] if reason else "unavailable"
            record = {
                "case": index,
                "mode": mode,
                "ms": result.elapsed_ms,
                "reason": code,
                "counts": dict(counts),
            }
            print(
                index,
                mode,
                code,
                result.elapsed_ms,
                counts["tp"],
                counts["expected"],
                flush=True,
            )
            records.append(
                {
                    **record,
                    "input": case["text"],
                    "output": result.draft_brief,
                    "tasks": [
                        r.statement
                        for r in result.requirements
                        if r.id in result.deliverables_checklist
                    ],
                    "conflicts": [c.explanation for c in result.conflicts],
                }
            )
            if mode == "rules_fallback" and (
                code.startswith("provider")
                or code in {"timeout", "candidate_schema", "unavailable"}
            ):
                return records, True
    return records, False


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--live", action="store_true")
    options.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    logging.disable(logging.CRITICAL)
    if args.prepare:
        groups = asyncio.run(prepare())
        OUTPUT.with_name("judge-input.json").write_text(
            json.dumps(groups, ensure_ascii=False)
        )
        raise SystemExit(0)
    rows, stopped = asyncio.run(run(args.live))
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(
        json.dumps({"stopped": stopped, "records": rows}, ensure_ascii=False)
    )
