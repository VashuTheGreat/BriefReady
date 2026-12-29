import time
from functools import lru_cache

import logfire
from fastapi import APIRouter, HTTPException, status
from langgraph.graph.state import CompiledStateGraph

from api.schemas.analysis import AnalysisRequest, AnalysisResponse
from src.agents.builder import create_graph
from src.agents.models import AgentState
from src.agents.models.structure.analyser import AgentOutput, generate_short_id

router = APIRouter(tags=["Analysis"])


@lru_cache(maxsize=1)
def get_analysis_graph() -> CompiledStateGraph:
    return create_graph()


@router.post(
    "/analyze",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze client request",
)
async def analyze_request(payload: AnalysisRequest) -> AnalysisResponse:
    start = time.perf_counter()
    analysis_id = generate_short_id("A")
    inputs = {
        "analysis_id": analysis_id,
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
            graph = get_analysis_graph()
            state = AgentState(
                user_input=payload.client_message,
                project_category=payload.project_category,
            )
            result = await graph.ainvoke(state)
            agent_output: AgentOutput | None = result.get("agent_output")
            if agent_output is None:
                raise ValueError("Graph completed without agent_output")

            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            response = AnalysisResponse(
                analysis_id=analysis_id,
                elapsed_ms=elapsed_ms,
                project_summary=agent_output.project_summary,
                requirements=agent_output.requirements,
                clarification_questions=agent_output.clarification_questions,
            )
            output = {
                "analysis_id": response.analysis_id,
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
                analysis_id=analysis_id,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Analysis failed",
            ) from exc
