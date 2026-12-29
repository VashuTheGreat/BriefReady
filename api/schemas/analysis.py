from pydantic import BaseModel, Field, field_validator

from src.agents.models.structure.analyser import (
    ClarificationQuestions,
    ProjectSummary,
    Requirements,
)


class AnalysisRequest(BaseModel):
    client_message: str = Field(
        min_length=1,
        max_length=20000,
        description="Raw client project request message to analyze.",
    )
    project_category: str = Field(
        default="other",
        min_length=1,
        max_length=100,
        description="Optional project category hint.",
    )
    session_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=64,
        description="Optional existing session ID to store analysis results in.",
    )

    @field_validator("client_message")
    @classmethod
    def validate_client_message(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("client_message must not be empty")
        return stripped

    @field_validator("project_category")
    @classmethod
    def validate_project_category(cls, value: str) -> str:
        stripped = value.strip()
        return stripped or "other"


class AnalysisResponse(BaseModel):
    analysis_id: str
    session_id: str
    elapsed_ms: float
    project_summary: ProjectSummary
    requirements: Requirements
    clarification_questions: list[ClarificationQuestions]
