"""Stateless v2 analysis contract."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from src.agents.models.structure.analyser import (
    PriorityLevel,
    ProjectSummary,
    RequirementCategory,
)

Text = Annotated[str, Field(pattern=r"\S")]
Offset = Annotated[int, Field(strict=True, ge=0)]


class ContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Requirement(ContractModel):
    id: Text
    category: RequirementCategory
    status: Literal["confirmed", "unclear", "missing"]
    statement: Text
    source_quote: Text | None
    start_offset: Offset | None
    end_offset: Offset | None
    clarification_question: Text | None
    priority: PriorityLevel
    scope_qualifier: Literal["required", "excluded", "optional", "conditional", "unknown"]
    provenance: Literal["source", "gap", "human"]

    @property
    def checklist_eligible(self) -> bool:
        return (
            self.status == "confirmed"
            and self.scope_qualifier == "required"
            and (self.provenance == "human" or self.category in {"functional", "integration"})
        )

    @model_validator(mode="after")
    def check_origin(self) -> Self:
        evidence = (self.source_quote, self.start_offset, self.end_offset)
        if (self.status == "missing") != (self.provenance == "gap"):
            raise ValueError("Only missing decisions use gap provenance")
        if self.provenance != "source":
            if any(value is not None for value in evidence):
                raise ValueError("Gaps and human decisions cannot cite original evidence")
        elif None in evidence or self.end_offset - self.start_offset != len(self.source_quote):
            raise ValueError("Source items require an exact nonempty span")
        if self.status == "confirmed" and self.scope_qualifier == "unknown":
            raise ValueError("A confirmed item needs a scope qualifier")
        return self


class Conflict(ContractModel):
    requirement_ids: list[Text] = Field(min_length=2)
    explanation: Text


class Question(ContractModel):
    requirement_ids: list[Text] = Field(min_length=1)
    question: Text
    priority: PriorityLevel


class CanonicalAnalysisResponse(ContractModel):
    analysis_id: Text
    original_text: Text = Field(max_length=20000)
    processing_mode: Literal["rules", "ai_assisted", "rules_fallback"]
    project_summary: ProjectSummary
    requirements: list[Requirement]
    conflicts: list[Conflict]
    clarification_questions: list[Question] = Field(max_length=5)
    deliverables_checklist: list[Text] = Field(description="Ordered requirement IDs")
    draft_brief: Text
    warnings: list[Text]
    elapsed_ms: float = Field(ge=0)

    @model_validator(mode="after")
    def check_references(self) -> Self:
        items = {item.id: item for item in self.requirements}
        if len(items) != len(self.requirements):
            raise ValueError("Duplicate requirement ID")
        for item in items.values():
            if item.provenance == "source" and (
                item.end_offset > len(self.original_text)
                or self.original_text[item.start_offset:item.end_offset] != item.source_quote
            ):
                raise ValueError("Evidence does not match original text")

        for link in [*self.conflicts, *self.clarification_questions]:
            ids = set(link.requirement_ids)
            if len(ids) != len(link.requirement_ids) or not ids <= items.keys():
                raise ValueError("Invalid or duplicate requirement reference")
        for conflict in self.conflicts:
            if any(items[key].status != "unclear" for key in conflict.requirement_ids):
                raise ValueError("Conflicting requirements must remain unclear")

        rank = {"high": 0, "medium": 1, "low": 2}
        priorities = [rank[q.priority] for q in self.clarification_questions]
        if priorities != sorted(priorities):
            raise ValueError("Questions must be ordered by decreasing priority")
        eligible = {
            key for key, item in items.items()
            if item.checklist_eligible
        }
        checklist = set(self.deliverables_checklist)
        if len(checklist) != len(self.deliverables_checklist) or not checklist <= eligible:
            raise ValueError("Checklist must reference distinct confirmed required deliverables")
        return self
