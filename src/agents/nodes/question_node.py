import time

import logfire
from langsmith import traceable

from src.services.llm.groq import get_llm

from ..models.state import AgentState
from ..models.structure.analyser import (
    ClarificationQuestions,
    ClarificationQuestionsOutput,
    generate_short_id,
    schema_without_id,
)
from ..prompts import QUESTION_PROMPT


@traceable(name="question_node", run_type="chain")
async def question_node(state: AgentState) -> dict[str, list[ClarificationQuestions]]:
    start = time.perf_counter()
    inputs = {
        "project_category": state.project_category,
        "input_chars": len(state.user_input),
        "history_len": len(state.chat_history),
    }
    with logfire.span(
        "agent.question_node",
        function="question_node",
        stage="agent_node",
        inputs=inputs,
    ) as span:
        try:
            schema = schema_without_id(ClarificationQuestionsOutput)
            llm = get_llm().with_structured_output(schema)
            chain = QUESTION_PROMPT | llm
            raw = await chain.ainvoke(
                {
                    "client_message": state.user_input,
                    "project_category": state.project_category,
                    "chat_history": state.chat_history,
                }
            )
            used_ids: set[str] = set()
            items = raw.get("questions", []) if isinstance(raw, dict) else []
            questions = [
                ClarificationQuestions.model_validate(
                    {
                        **item,
                        "id": generate_short_id("Q", used_ids),
                    }
                )
                for item in items
            ]
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {
                "questions_count": len(questions),
                "question_ids": [item.id for item in questions],
                "questions": [item.model_dump() for item in questions],
            }
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "question_node completed",
                function="question_node",
                stage="agent_node",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return {"clarification_questions": questions}
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "question_node failed",
                function="question_node",
                stage="agent_node",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise
