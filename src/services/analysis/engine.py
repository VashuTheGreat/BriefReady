import asyncio
from itertools import islice
from time import perf_counter
from uuid import uuid4

import logfire
from langsmith import tracing_context
from pydantic import ValidationError

from api.schemas.analysis import CanonicalAnalysisRequest
from api.schemas.canonical import CanonicalAnalysisResponse
from src.agents.builder import create_candidate_graph
from src.agents.models import AgentState
from src.agents.models.structure.analyser import Requirements
from src.config.settings import get_settings

from .composition import compose, gaps, questions
from .conflicts import detect
from .evidence import ReviewRejected, review_candidates, validate
from .rules import INSTRUCTION, extract, project_category

TIMEOUT_SECONDS = 10
MAX_ITEMS = 128


async def model_candidates(text: str, category: str) -> Requirements:
    with tracing_context(enabled=False), logfire.suppress_instrumentation():
        async with asyncio.timeout(TIMEOUT_SECONDS):
            result = await create_candidate_graph().ainvoke(
                AgentState(user_input=text, project_category=category),
                config={"recursion_limit": 3, "callbacks": []},
            )
            return Requirements.model_validate(result["requirements"])


async def analyze(request: CanonicalAnalysisRequest) -> CanonicalAnalysisResponse:
    start = perf_counter()
    source = request.client_message
    category = project_category(request.project_category, source)
    mode = "rules"
    warnings = []
    suspicious = bool(INSTRUCTION.search(source))
    if suspicious:
        warnings.append(
            "Instruction-like content was skipped. Review the remaining scope."
        )
    candidates = list(islice(extract(source), MAX_ITEMS + 1))
    if len(candidates) > MAX_ITEMS:
        warnings.append(
            "Only the first 128 items were reviewed. Split the request and check remaining scope."
        )
    rows = [item for item in candidates[:MAX_ITEMS] if validate(source, item, item)]
    conflicts = detect(rows)
    if len(candidates) > MAX_ITEMS:
        # Later clauses may contradict the visible subset.
        for row in rows:
            if row.status == "confirmed":
                row.status = "unclear"
                row.clarification_question = (
                    "Which items still apply after reviewing the full request?"
                )
    if request.ai_consent:
        mode = "rules_fallback"
        if (
            suspicious
            or not get_settings().groq_api_key.strip()
            or len(candidates) > MAX_ITEMS
        ):
            warnings.append(
                "AI assistance was unavailable or skipped. Local rules were used."
            )
        else:
            stage = "provider"
            try:
                raw = await model_candidates(source, category)
                stage = "mapping"
                rows = review_candidates(source, rows, raw)
                mode = "ai_assisted"
            except Exception as exc:  # noqa: BLE001
                if isinstance(exc, ReviewRejected):
                    code = (
                        str(exc)
                        if str(exc)
                        in {
                            "quote_missing",
                            "quote_ambiguous",
                            "gap_unnamed",
                            "empty_candidates",
                            "claim_rewritten",
                            "duplicate_status",
                            "invalid_offsets",
                            "empty_clause",
                            "clause_mismatch",
                            "scope_mismatch",
                            "partial_clause",
                        }
                        else "review_error"
                    )
                elif isinstance(exc, TimeoutError):
                    code = "timeout"
                elif (
                    isinstance(exc, (ValidationError, ValueError))
                    and stage == "provider"
                ):
                    code = "candidate_schema"
                elif getattr(exc, "status_code", None) == 429:
                    code = "provider_limit"
                else:
                    code = stage + "_error"
                warnings.append(
                    f"AI review unavailable. Local rules were used ({code})."
                )
    rows.extend(gaps(category, rows))
    asks = questions(rows, conflicts)
    summary, checklist, brief = compose(category, rows, asks)
    return CanonicalAnalysisResponse(
        analysis_id=str(uuid4()),
        original_text=source,
        processing_mode=mode,
        project_summary=summary,
        requirements=rows,
        conflicts=conflicts,
        clarification_questions=asks,
        deliverables_checklist=checklist,
        draft_brief=brief,
        warnings=warnings,
        elapsed_ms=round((perf_counter() - start) * 1000, 2),
    )
