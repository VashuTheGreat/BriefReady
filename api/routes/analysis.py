import time
from functools import lru_cache
from typing import Annotated
from uuid import uuid4

import logfire
from fastapi import APIRouter, Depends, HTTPException, status
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from api.schemas.analysis import AnalysisRequest, AnalysisResponse
from api.schemas.tables.analysis_table import AnalysisTable
from src.agents.builder import create_graph
from src.agents.models import AgentState
from src.agents.models.structure.analyser import AgentOutput
from src.services.database import get_db_session

router = APIRouter(tags=["Analysis"])


@lru_cache(maxsize=1)
def get_analysis_graph() -> CompiledStateGraph:
    return create_graph()


@router.post(
    "/analyze",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze with Groq and store results (legacy, requires ai_consent=true)",
    responses={409: {"description": "Local analysis is not available on v1"}},
)
async def analyze_request(
    payload: AnalysisRequest,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> AnalysisResponse:
    if not payload.ai_consent:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Local analysis is not available on v1. No AI request was sent.",
        )
    start = time.perf_counter()
    session_id = payload.session_id or str(uuid4())
    inputs = {
        "analysis_id": session_id,
        "session_id": session_id,
        "existing_session": payload.session_id is not None,
        "project_category": payload.project_category,
        "input_chars": len(payload.client_message),
    }
    with logfire.span(
        "api.analyze_request",
        function="analyze_request",
        stage="api_route",
        inputs=inputs,
    ) as span:
        try:
            record: AnalysisTable | None = None
            if payload.session_id is not None:
                record = await db.get(AnalysisTable, payload.session_id)
                if record is None:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Session not found",
                    )

            graph = get_analysis_graph()
            state = AgentState(
                user_input=payload.client_message,
                project_category=payload.project_category,
            )
            result = await graph.ainvoke(state)
            agent_output: AgentOutput | None = result.get("agent_output")
            if agent_output is None:
                raise ValueError("Graph completed without agent_output")

            user_message_payload = {
                "client_message": payload.client_message,
                "project_category": payload.project_category,
            }
            project_summary_payload = agent_output.project_summary.model_dump()
            requirements_payload = agent_output.requirements.model_dump()
            questions_payload = [
                item.model_dump() for item in agent_output.clarification_questions
            ]

            if record is None:
                record = AnalysisTable(
                    id=session_id,
                    session_name=agent_output.project_summary.title[:255],
                    user_message=user_message_payload,
                    project_summary=project_summary_payload,
                    requirements=requirements_payload,
                    clarification_questions=questions_payload,
                )
                db.add(record)
            else:
                record.user_message = user_message_payload
                record.project_summary = project_summary_payload
                record.requirements = requirements_payload
                record.clarification_questions = questions_payload

            await db.commit()
            await db.refresh(record)

            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            response = AnalysisResponse(
                analysis_id=record.id,
                session_id=record.id,
                elapsed_ms=elapsed_ms,
                project_summary=agent_output.project_summary,
                requirements=agent_output.requirements,
                clarification_questions=agent_output.clarification_questions,
            )
            output = {
                "analysis_id": response.analysis_id,
                "session_id": response.session_id,
                "project_category": response.project_summary.category,
                "confirmed_count": len(response.requirements.confirmed),
                "uncertain_count": len(response.requirements.uncertain),
                "missing_count": len(response.requirements.missing),
                "questions_count": len(response.clarification_questions),
                "response": response.model_dump(),
            }
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "analyze_request completed",
                function="analyze_request",
                stage="api_route",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return response
        except HTTPException:
            raise
        except Exception as exc:
            await db.rollback()
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "analyze_request failed",
                function="analyze_request",
                stage="api_route",
                status="error",
                elapsed_ms=elapsed_ms,
                session_id=session_id,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Analysis failed",
            ) from exc
