import time

import logfire
from langsmith import traceable

from ..models import AgentState
from ..models.structure.analyser import AgentOutput


@traceable(name="reducer_node", run_type="chain")
async def reducer_node(state: AgentState) -> dict[str, AgentOutput]:
    start = time.perf_counter()
    inputs = {
        "has_summary": state.project_summary is not None,
        "has_requirements": state.requirements is not None,
        "questions_count": len(state.clarification_questions),
    }
    with logfire.span(
        "agent.reducer_node",
        function="reducer_node",
        stage="agent_node",
        inputs=inputs,
    ) as span:
        try:
            if state.project_summary is None:
                raise ValueError("Missing project_summary in AgentState")
            if state.requirements is None:
                raise ValueError("Missing requirements in AgentState")

            res = AgentOutput(
                project_summary=state.project_summary,
                requirements=state.requirements,
                clarification_questions=state.clarification_questions,
            )
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {
                "project_category": res.project_summary.category,
                "confirmed_count": len(res.requirements.confirmed),
                "uncertain_count": len(res.requirements.uncertain),
                "missing_count": len(res.requirements.missing),
                "questions_count": len(res.clarification_questions),
                "agent_output": res.model_dump(),
            }
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "reducer_node completed",
                function="reducer_node",
                stage="agent_node",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return {"agent_output": res}
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "reducer_node failed",
                function="reducer_node",
                stage="agent_node",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise
