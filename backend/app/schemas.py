"""Pydantic request and response schemas for Jana-Nidhi."""

from datetime import date, datetime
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


class DynamicQuestionOut(BaseModel):
    """Dynamic question field derived from active schemes' eligibility rules."""

    field: str
    code: str
    input_type: Literal["number", "boolean", "select", "text"]
    data_type: Literal["number", "boolean", "enum"]
    options: list[str] | None = None
    enum_options: list[str] | None = None
    i18n_key: str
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
    benefit_kind: str = "cash"
    annual_benefit: float | None = None
    deadline: date | None = None
    score: float
    score_breakdown: dict[str, Any] = Field(default_factory=dict)
    reasons: list[str]
    is_sample: bool
    verification_status: str = "unverified"
    personas: list[str] = Field(default_factory=list)


class NeedInfoSchemeOut(BaseModel):
    """Scheme requiring additional attributes."""

    id: int
    code: str
    name: str
    missing: list[str]
    personas: list[str] = Field(default_factory=list)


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
    benefit_kind: str = "cash"
    annual_benefit_value: float | None = None
    deadline_date: date | None = None
    is_rolling: bool
    difficulty: int
    apply_url: str
    source_url: str | None = None
    last_verified_on: date | None = None
    verification_status: str = "unverified"
    verified_by: str | None = None
    verified_on: date | None = None
    verification_note: str | None = None
    is_active: bool
    is_sample: bool
    personas: list[str]
    documents: list[SchemeDocumentOut]
    rules: list[SchemeRuleOut]


import re

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AdminLoginRequest(BaseModel):
    """Admin login credentials."""

    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=1, max_length=255)


class TokenResponse(BaseModel):
    """JWT access token response."""

    access_token: str
    token_type: str = "bearer"


class AdminRuleIn(BaseModel):
    """Rule payload for creating a rule on a scheme."""

    group_no: int = Field(default=1, ge=1)
    attribute_code: str = Field(..., min_length=1, max_length=64)
    operator: str = Field(..., min_length=1, max_length=16)
    value: Any
    reason_en: str = Field(..., min_length=1, max_length=512)
    reason_kn: str = Field(..., min_length=1, max_length=512)


class AdminRuleOut(BaseModel):
    """Rule response for admin endpoints."""

    id: int
    scheme_id: int
    group_no: int
    attribute_code: str
    operator: str
    value: Any
    reason_en: str
    reason_kn: str


class AdminSchemeDocumentIn(BaseModel):
    """Document link input for scheme creation."""

    document_id: int
    is_mandatory: bool = True


class AdminSchemeCreate(BaseModel):
    """Create a new scheme."""

    code: str = Field(..., min_length=1, max_length=64)
    name_en: str = Field(..., min_length=1, max_length=255)
    name_kn: str = Field(..., min_length=1, max_length=255)
    description_en: str = Field(..., min_length=1)
    description_kn: str = Field(..., min_length=1)
    level: Literal["central", "state", "private", "csr"]
    state_code: str | None = Field(default=None, max_length=16)
    provider: str = Field(..., min_length=1, max_length=255)
    benefit_type: str = Field(..., min_length=1, max_length=64)
    benefit_kind: Literal["cash", "cover", "in_kind"] = "cash"
    annual_benefit_value: float | None = Field(default=None, ge=0)
    deadline_date: date | None = None
    is_rolling: bool = False
    difficulty: int = Field(default=3, ge=1, le=5)
    apply_url: str = Field(..., min_length=1, max_length=512)
    source_url: str | None = Field(default=None, max_length=512)
    last_verified_on: date | None = None
    is_active: bool = True
    is_sample: bool = True
    persona_codes: list[str] = Field(default_factory=list)
    rules: list[AdminRuleIn] = Field(default_factory=list)
    documents: list[AdminSchemeDocumentIn] = Field(default_factory=list)


class AdminSchemeUpdate(BaseModel):
    """Partial/full update of an existing scheme."""

    name_en: str | None = Field(default=None, min_length=1, max_length=255)
    name_kn: str | None = Field(default=None, min_length=1, max_length=255)
    description_en: str | None = Field(default=None, min_length=1)
    description_kn: str | None = Field(default=None, min_length=1)
    level: Literal["central", "state", "private", "csr"] | None = None
    state_code: str | None = Field(default=None, max_length=16)
    provider: str | None = Field(default=None, min_length=1, max_length=255)
    benefit_type: str | None = Field(default=None, min_length=1, max_length=64)
    benefit_kind: Literal["cash", "cover", "in_kind"] | None = None
    annual_benefit_value: float | None = Field(default=None, ge=0)
    deadline_date: date | None = None
    is_rolling: bool | None = None
    difficulty: int | None = Field(default=None, ge=1, le=5)
    apply_url: str | None = Field(default=None, min_length=1, max_length=512)
    source_url: str | None = Field(default=None, max_length=512)
    last_verified_on: date | None = None
    verification_status: Literal["unverified", "verified"] | None = None
    verification_note: str | None = Field(default=None, max_length=512)
    is_active: bool | None = None
    is_sample: bool | None = None
    persona_codes: list[str] | None = None


class AdminVerifyRequest(BaseModel):
    """Optional payload when verifying a scheme."""

    is_sample: bool | None = None


class AdminSchemeOut(BaseModel):
    """Admin scheme list/detail summary."""

    id: int
    code: str
    name_en: str
    name_kn: str
    description_en: str
    description_kn: str
    level: str
    state_code: str | None = None
    provider: str
    benefit_type: str
    benefit_kind: str = "cash"
    annual_benefit_value: float | None = None
    deadline_date: date | None = None
    is_rolling: bool
    difficulty: int
    apply_url: str
    source_url: str | None = None
    last_verified_on: date | None = None
    verification_status: str = "unverified"
    verified_by: str | None = None
    verified_on: date | None = None
    verification_note: str | None = None
    is_active: bool
    is_sample: bool
    rule_count: int
    personas: list[str]


class AdminDocumentCreate(BaseModel):
    """Create a document type."""

    name_en: str = Field(..., min_length=1, max_length=255)
    name_kn: str = Field(..., min_length=1, max_length=255)


class AdminDocumentOut(BaseModel):
    """Document catalog item."""

    id: int
    name_en: str
    name_kn: str


class ReminderCreate(BaseModel):
    """Citizen deadline reminder subscription request."""

    email: str | None = Field(default=None, min_length=5, max_length=255)
    phone_number: str | None = Field(default=None, min_length=10, max_length=20)
    scheme_id: int
    remind_on: date | None = None
    channel: Literal["email", "sms"] = "email"

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str | None) -> str | None:
        """Validate email format without external dependencies."""
        if value is None:
            return None
        cleaned = value.strip().lower()
        if not _EMAIL_RE.match(cleaned):
            raise ValueError("Invalid email address")
        return cleaned


class ReminderOut(BaseModel):
    """Deadline reminder response."""

    id: int
    user_id: int | None = None
    email: str | None = None
    phone_number: str | None = None
    scheme_id: int
    remind_on: date
    channel: str
    sent: bool


class MyReminderOut(BaseModel):
    """Authenticated user's saved reminder with scheme metadata."""

    id: int
    scheme_id: int
    scheme_code: str
    scheme_name: str
    deadline_date: date | None = None
    is_rolling: bool
    source_url: str | None = None
    apply_url: str
    email: str | None = None
    phone_number: str | None = None
    channel: str = "email"
    remind_on: date
    sent: bool


class UserSignupRequest(BaseModel):
    """Citizen email signup payload."""

    email: str = Field(..., min_length=5, max_length=255)
    full_name: str = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    preferred_lang: str = Field(default="en", min_length=2, max_length=8)

    @field_validator("email")
    @classmethod
    def validate_user_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if not _EMAIL_RE.match(cleaned):
            raise ValueError("Invalid email address")
        return cleaned

    @field_validator("preferred_lang")
    @classmethod
    def validate_preferred_lang(cls, value: str) -> str:
        return value if value in SUPPORTED_LANGUAGES else "en"


class UserLoginRequest(BaseModel):
    """Citizen email login payload."""

    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def validate_login_email(cls, value: str) -> str:
        return value.strip().lower()


class UserOut(BaseModel):
    """Public citizen user profile."""

    id: int
    email: str | None = None
    phone_number: str | None = None
    full_name: str
    preferred_lang: str
    preferred_channel: str = "email"
    persona_code: str | None = None
    profile_answers: dict[str, Any] | None = None
    created_at: datetime


class PhoneOtpRequest(BaseModel):
    """Request a 6-digit OTP for a 10-digit Indian mobile number."""

    phone_number: str = Field(..., min_length=10, max_length=20)
    purpose: Literal["login", "signup"] = "login"


class PhoneOtpVerifyRequest(BaseModel):
    """Verify a 6-digit OTP and sign in / register."""

    phone_number: str = Field(..., min_length=10, max_length=20)
    otp_code: str = Field(..., min_length=4, max_length=8)
    full_name: str | None = Field(default=None, max_length=255)
    preferred_lang: str = Field(default="en", min_length=2, max_length=8)

    @field_validator("preferred_lang")
    @classmethod
    def validate_otp_lang(cls, value: str) -> str:
        return value if value in SUPPORTED_LANGUAGES else "en"


class UserProfileUpdate(BaseModel):
    """Authenticated user profile persistence payload."""

    persona_code: str = Field(..., min_length=1, max_length=64)
    profile_answers: dict[str, Any] = Field(default_factory=dict)


class SearchHistoryCreate(BaseModel):
    """Save a search history entry for the logged-in user."""

    persona_code: str = Field(..., min_length=1, max_length=64)
    profile_answers: dict[str, Any] = Field(default_factory=dict)
    match_count: int = Field(default=0, ge=0)
    label: str | None = Field(default=None, max_length=255)


class SearchHistoryOut(BaseModel):
    """Search history entry returned to the logged-in user."""

    id: int
    persona_code: str
    profile_answers: dict[str, Any]
    match_count: int
    label: str | None = None
    created_at: datetime


class UserAuthResponse(BaseModel):
    """JWT + user profile returned on signup/login."""

    access_token: str
    token_type: str = "bearer"
    user: UserOut
