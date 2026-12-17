"""Pydantic request and response schemas for Jana-Nidhi."""

from datetime import date
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

from app.config import SUPPORTED_LANGUAGES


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
    lang: str = "en"
    answers: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] | None = None

    @field_validator("lang")
    @classmethod
    def validate_lang(cls, value: str) -> str:
        """Ensure lang is in SUPPORTED_LANGUAGES."""
        if value not in SUPPORTED_LANGUAGES:
            raise ValueError(
                f"Unsupported language '{value}'. Supported: {SUPPORTED_LANGUAGES}"
            )
        return value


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
    score_breakdown: dict[str, Any] = Field(default_factory=dict)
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


class SchemeDocumentOut(BaseModel):
    """Document requirement for a scheme."""

    id: int
    name: str
    name_en: str
    name_kn: str
    is_mandatory: bool


class SchemeRuleOut(BaseModel):
    """Readable eligibility rule for a scheme."""

    group_no: int
    attribute_code: str
    operator: str
    value: Any
    reason: str
    reason_en: str
    reason_kn: str


class SchemeDetailOut(BaseModel):
    """Full bilingual scheme detail response."""

    id: int
    code: str
    name: str
    name_en: str
    name_kn: str
    description: str
    description_en: str
    description_kn: str
    level: str
    state_code: str | None = None
    provider: str
    benefit_type: str
    annual_benefit_value: float
    deadline_date: date | None = None
    is_rolling: bool
    difficulty: int
    apply_url: str
    source_url: str | None = None
    last_verified_on: date | None = None
    is_active: bool
    is_sample: bool
    personas: list[str]
    documents: list[SchemeDocumentOut]
    rules: list[SchemeRuleOut]
