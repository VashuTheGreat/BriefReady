import json
import time

import logfire
from langsmith import traceable

from src.services.llm.groq import get_llm

from ..models.state import AgentState
from ..models.structure.analyser import (
    ConfirmedRequirements,
    MissingRequirements,
    Requirements,
    UncertainRequirements,
    generate_short_id,
    schema_without_id,
)
from ..prompts import REQUIREMENTS_PROMPT


async def extract_requirements(
    state: AgentState, *, private: bool = False
) -> dict[str, Requirements]:
    """Shared structured inference without the legacy content logging wrapper."""
    schema = schema_without_id(Requirements)
    if private:
        for definition in [schema, *schema["$defs"].values()]:
            if definition.get("type") == "object":
                definition["additionalProperties"] = False
        schema["$defs"]["ConfirmedRequirements"]["properties"]["requirement"][
            "description"
        ] = "Copy the complete source clause exactly, identical to evidence, including negations. Never paraphrase."
    model = get_llm(temperature=0, bounded=True) if private else get_llm()
    if private and model.model_name in {"openai/gpt-oss-20b", "openai/gpt-oss-120b"}:
        llm = model.with_structured_output(schema, method="json_schema", strict=False)
    else:
        llm = model.with_structured_output(schema)
    message = state.user_input
    if private:
        from src.services.analysis.conflicts import detect
        from src.services.analysis.rules import extract

        clauses = list(extract(message))
        detect(clauses)
        message = json.dumps(
            {
                "source": message,
                "review_units": [
                    {
                        "quote": r.statement,
                        "status": r.status,
                        "scope": r.scope_qualifier,
                    }
                    for r in clauses
                ],
            },
            ensure_ascii=False,
        )
    chain = REQUIREMENTS_PROMPT | llm
    raw = await chain.ainvoke(
        {
            "client_message": message,
            "project_category": state.project_category,
            "chat_history": state.chat_history,
        }
    )
    if private:
        if not isinstance(raw, dict) or raw.keys() - {
            "confirmed",
            "uncertain",
            "missing",
        }:
            raise ValueError("Invalid requirements output")
        for key, model in (
            ("confirmed", ConfirmedRequirements),
            ("uncertain", UncertainRequirements),
            ("missing", MissingRequirements),
        ):
            rows = raw.get(key, [])
            if not isinstance(rows, list) or len(rows) > 64:
                raise ValueError("Invalid candidate list")
            if any(
                not isinstance(item, dict)
                or item.keys() - (model.model_fields.keys() - {"id"})
                for item in rows
            ):
                raise ValueError("Unexpected candidate fields")
    used_ids: set[str] = set()
    payload = raw if isinstance(raw, dict) else {}
    confirmed = [
        {
            **item,
            "id": generate_short_id("R", used_ids),
        }
        for item in payload.get("confirmed", [])
    ]
    uncertain = [
        {
            **item,
            "id": generate_short_id("U", used_ids),
        }
        for item in payload.get("uncertain", [])
    ]
    requirements = Requirements.model_validate(
        {
            "confirmed": confirmed,
            "uncertain": uncertain,
            "missing": payload.get("missing", []),
        }
    )
    return {"requirements": requirements}


@traceable(name="requirement_node", run_type="chain")
async def requirement_node(state: AgentState) -> dict[str, Requirements]:
    start = time.perf_counter()
    inputs = {
        "project_category": state.project_category,
        "input_chars": len(state.user_input),
        "history_len": len(state.chat_history),
    }
    with logfire.span(
        "agent.requirement_node",
        function="requirement_node",
        stage="agent_node",
        inputs=inputs,
    ) as span:
        try:
            requirements = (await extract_requirements(state))["requirements"]
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {
                "confirmed_count": len(requirements.confirmed),
                "uncertain_count": len(requirements.uncertain),
                "missing_count": len(requirements.missing),
                "confirmed_ids": [item.id for item in requirements.confirmed],
                "uncertain_ids": [item.id for item in requirements.uncertain],
                "requirements": requirements.model_dump(),
            }
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "requirement_node completed",
                function="requirement_node",
                stage="agent_node",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return {"requirements": requirements}
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "requirement_node failed",
                function="requirement_node",
                stage="agent_node",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise
