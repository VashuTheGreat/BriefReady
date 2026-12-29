from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SessionCreateRequest(BaseModel):
    session_name: str = Field(
        min_length=1,
        max_length=255,
        description="Display name for the new analysis session.",
    )

    @field_validator("session_name")
    @classmethod
    def validate_session_name(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("session_name must not be empty")
        return stripped


class SessionUpdateRequest(BaseModel):
    session_name: str | None = Field(default=None, min_length=1, max_length=255)
    user_message: dict[str, Any] | None = None
    project_summary: dict[str, Any] | None = None
    requirements: dict[str, Any] | None = None
    clarification_questions: list[dict[str, Any]] | None = None

    @field_validator("session_name")
    @classmethod
    def validate_session_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError("session_name must not be empty")
        return stripped


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    session_name: str
    user_message: dict[str, Any] | None = None
    project_summary: dict[str, Any] | None = None
    requirements: dict[str, Any] | None = None
    clarification_questions: list[dict[str, Any]] | None = None
    created_at: datetime
    updated_at: datetime
