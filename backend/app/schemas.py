"""Pydantic request and response schemas for Jana-Nidhi."""

from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, Field


class PersonaOut(BaseModel):
    """Public persona summary."""

    id: int
    code: str
    name: str
    name_en: str
    name_kn: str


class QuestionOut(BaseModel):
    """Ordered persona question metadata."""

    code: str
    data_type: Literal["number", "boolean", "enum"]
    enum_options: list[str] | None = None
    question: str
    question_en: str
    question_kn: str
    help: str | None = None
    help_en: str | None = None
    help_kn: str | None = None
    display_order: int
    is_core: bool


class MatchRequest(BaseModel):
    """Stateless eligibility matching request."""

    persona: str = Field(..., min_length=1, max_length=64)
    lang: Literal["en", "kn"] = "en"
    answers: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] | None = None


class EligibleSchemeOut(BaseModel):
    """Eligible scheme summary in match response."""

    id: int
    code: str
    name: str
    level: str
    benefit_type: str
    annual_benefit: float
    deadline: date | None = None
    score: float
    reasons: list[str]
    is_sample: bool


class NeedInfoSchemeOut(BaseModel):
    """Scheme requiring additional attributes."""

    id: int
    code: str
    name: str
    missing: list[str]


class MatchResponse(BaseModel):
    """Response from POST /match."""

    eligible: list[EligibleSchemeOut]
    need_info: list[NeedInfoSchemeOut]
    next_question: QuestionOut | None = None
    not_eligible_count: int
