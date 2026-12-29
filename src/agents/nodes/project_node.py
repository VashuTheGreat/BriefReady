import time

import logfire
from langsmith import traceable

from src.services.llm.groq import get_llm

from ..models.state import AgentState
from ..models.structure.analyser import ProjectSummary
from ..prompts import PROJECT_PROMPT


@traceable(name="project_node", run_type="chain")
async def project_node(state: AgentState) -> dict[str, ProjectSummary]:
    start = time.perf_counter()
    inputs = {
        "project_category": state.project_category,
        "input_chars": len(state.user_input),
        "history_len": len(state.chat_history),
    }
    with logfire.span(
        "agent.project_node",
        function="project_node",
        stage="agent_node",
        inputs=inputs,
    ) as span:
        try:
            llm = get_llm().with_structured_output(ProjectSummary)
            chain = PROJECT_PROMPT | llm
            res: ProjectSummary = await chain.ainvoke(
                {
                    "client_message": state.user_input,
                    "project_category": state.project_category,
                    "chat_history": state.chat_history,
                }
            )
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = res.model_dump()
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "project_node completed",
                function="project_node",
                stage="agent_node",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return {"project_summary": res}
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "project_node failed",
                function="project_node",
                stage="agent_node",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise
