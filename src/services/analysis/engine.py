import asyncio
from itertools import islice
from time import perf_counter
from uuid import uuid4

import logfire
from langsmith import tracing_context

from api.schemas.analysis import CanonicalAnalysisRequest
from api.schemas.canonical import CanonicalAnalysisResponse
from src.agents.builder import create_candidate_graph
from src.agents.models import AgentState
from src.agents.models.structure.analyser import Requirements
from src.config.settings import get_settings

from .composition import compose, gaps, questions
from .conflicts import detect
from .evidence import review_candidates, validate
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
            try:
                raw = await model_candidates(source, category)
                rows = review_candidates(source, rows, raw)
                mode = "ai_assisted"
            except Exception:  # noqa: BLE001 - Any provider or graph failure must preserve local results.
                warnings.append(
                    "AI assistance failed or returned unsupported evidence. Local rules were used."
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
