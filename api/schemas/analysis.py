from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator

from src.agents.models.structure.analyser import (
    ClarificationQuestions,
    ProjectSummary,
    Requirements,
)


class CanonicalAnalysisRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ai_consent: StrictBool = Field(
        default=False, description="Allow external AI processing for this request only."
    )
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

    @field_validator("client_message")
    @classmethod
    def validate_client_message(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("client_message must not be empty")
        return value

    @field_validator("project_category")
    @classmethod
    def validate_project_category(cls, value: str) -> str:
        stripped = value.strip()
        return stripped or "other"


class AnalysisRequest(CanonicalAnalysisRequest):
    """Session-capable v1 payload. Retain legacy handling of extra fields."""

    model_config = ConfigDict(extra="ignore")
    session_id: str | None = Field(default=None, min_length=1, max_length=64)


class AnalysisResponse(BaseModel):
    analysis_id: str
    session_id: str
    elapsed_ms: float
    project_summary: ProjectSummary
    requirements: Requirements
    clarification_questions: list[ClarificationQuestions]
