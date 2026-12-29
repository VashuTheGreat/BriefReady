from langchain_core.messages import AnyMessage
from pydantic import BaseModel, Field

from .structure.analyser import (
    AgentOutput,
    ClarificationQuestions,
    ProjectSummary,
    Requirements,
)


class AgentState(BaseModel):
    user_input: str
    project_category: str = "other"
    chat_history: list[AnyMessage] = Field(default_factory=list)
    project_summary: ProjectSummary | None = None
    requirements: Requirements | None = None
    clarification_questions: list[ClarificationQuestions] = Field(default_factory=list)
    agent_output: AgentOutput | None = None
