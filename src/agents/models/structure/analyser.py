import copy
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field

PriorityLevel = Literal["high", "medium", "low"]
ProjectCategory = Literal[
    "website_and_web_application",
    "mobile_application",
    "general_software_or_internal_tool",
    "dashboard_and_data_product",
    "ui_ux_or_graphic_design",
    "marketing_and_content_work",
    "business_or_operational_project",
    "other",
]
RequirementCategory = Literal[
    "functional",
    "non_functional",
    "timeline",
    "budget",
    "constraint",
    "integration",
    "platform",
    "responsibility",
    "other",
]


def generate_short_id(prefix: str, used: set[str] | None = None) -> str:
    while True:
        candidate = f"{prefix}{uuid4().hex[:3]}"
        if used is None or candidate not in used:
            if used is not None:
                used.add(candidate)
            return candidate


def schema_without_id(model_cls: type[BaseModel]) -> dict[str, Any]:
    schema = copy.deepcopy(model_cls.model_json_schema())

    def strip(node: Any) -> None:
        if isinstance(node, dict):
            props = node.get("properties")
            if isinstance(props, dict):
                props.pop("id", None)
            required = node.get("required")
            if isinstance(required, list) and "id" in required:
                node["required"] = [item for item in required if item != "id"]
            for value in node.values():
                strip(value)
        elif isinstance(node, list):
            for item in node:
                strip(item)

    strip(schema)
    return schema


class ConfirmedRequirements(BaseModel):
    id: str = Field(
        description="Unique identifier for the confirmed requirement, e.g. Ra1b."
    )
    category: RequirementCategory = Field(
        default="functional",
        description="Category of the requirement based only on what the client stated.",
    )
    title: str = Field(
        description="Short concise label summarizing the confirmed requirement."
    )
    requirement: str = Field(
        description="Clear, factual statement of the requirement strictly supported by the client message."
    )
    evidence: str = Field(
        description="Exact verbatim quote copied directly from the client message that supports this requirement."
    )
    priority: PriorityLevel = Field(
        default="medium",
        description="Planning priority inferred from client emphasis or core scope impact: high, medium, or low.",
    )
    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="Confidence score between 0.0 and 1.0 that the evidence directly supports the statement.",
    )


class UncertainRequirements(BaseModel):
    id: str = Field(
        description="Unique identifier for the ambiguous or unclear item, e.g. Ua1b."
    )
    phrase: str = Field(
        description="Exact vague, subjective, or ambiguous phrase quoted from the client message."
    )
    reason: str = Field(
        description="Explanation of why this phrase is unclear, subjective, or insufficient for scoping."
    )
    suggested_clarification: str = Field(
        default="",
        description="Specific detail that should be clarified with the client to resolve this ambiguity.",
    )


class MissingRequirements(BaseModel):
    field: str = Field(
        description="Name of the missing project detail relevant to this project category."
    )
    reason: str = Field(
        description="Explanation of why this missing information matters for planning or delivery."
    )
    impact: PriorityLevel = Field(
        default="medium",
        description="Impact of leaving this information unspecified: high, medium, or low.",
    )


class Requirements(BaseModel):
    confirmed: list[ConfirmedRequirements] = Field(
        default_factory=list,
        description="Explicit requirements clearly stated and directly backed by verbatim quotes from the client message.",
    )
    uncertain: list[UncertainRequirements] = Field(
        default_factory=list,
        description="Vague, subjective, contradictory, or ambiguous phrases needing clarification.",
    )
    missing: list[MissingRequirements] = Field(
        default_factory=list,
        description="Context-appropriate project details not mentioned in the client message.",
    )


class ProjectSummary(BaseModel):
    category: ProjectCategory = Field(
        description="Project category matching one of the supported BriefReady categories: website_and_web_application, mobile_application, general_software_or_internal_tool, dashboard_and_data_product, ui_ux_or_graphic_design, marketing_and_content_work, business_or_operational_project, or other."
    )
    title: str = Field(
        description="Concise project title summarizing what the client wants to build."
    )
    description: str = Field(
        description="Objective summary of the client request using only explicitly stated facts without inventing scope."
    )
    objectives: list[str] = Field(
        default_factory=list,
        description="Explicit business goals or intended outcomes stated by the client.",
    )
    target_audience: str | None = Field(
        default=None,
        description="Target users or stakeholders if explicitly stated, otherwise null.",
    )
    timeline: str | None = Field(
        default=None,
        description="Mentioned deadline or timeline phrase if stated, otherwise null.",
    )
    budget: str | None = Field(
        default=None,
        description="Mentioned budget amount or range if stated, otherwise null.",
    )


class ClarificationQuestions(BaseModel):
    id: str = Field(
        description="Unique identifier for the clarification question, e.g. Qa1b."
    )
    topic: str = Field(
        default="general",
        description="Short topic grouping such as scope, timeline, budget, design, integration, or users.",
    )
    question: str = Field(
        description="Clear, direct, client-friendly question that resolves an ambiguity or missing detail."
    )
    reason: str = Field(
        default="",
        description="Brief explanation of why this question helps finalize project scope.",
    )
    priority: PriorityLevel = Field(
        description="Priority based on planning impact: high, medium, or low."
    )


class ClarificationQuestionsOutput(BaseModel):
    questions: list[ClarificationQuestions] = Field(
        default_factory=list,
        description="Prioritized list of clarification questions generated from ambiguities and missing information.",
    )


class AgentOutput(BaseModel):
    project_summary: ProjectSummary = Field(
        description="Structured high-level summary of the project request."
    )
    requirements: Requirements = Field(
        description="Structured breakdown of confirmed, uncertain, and missing requirements."
    )
    clarification_questions: list[ClarificationQuestions] = Field(
        default_factory=list,
        description="Prioritized clarification questions for the client.",
    )
