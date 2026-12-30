"""Citizen email & phone OTP signup, login, and profile endpoints."""

import logging
import re
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Attribute, OtpCode, Persona, User
from app.routers.match import _validate_answers
from app.schemas import (
    PhoneOtpRequest,
    PhoneOtpVerifyRequest,
    UserAuthResponse,
    UserLoginRequest,
    UserOut,
    UserProfileUpdate,
    UserSignupRequest,
)
from app.services.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.services.sms import send_otp_sms

logger = logging.getLogger("jana_nidhi.auth")
router = APIRouter(prefix="/auth", tags=["auth"])

_INDIAN_MOBILE_RE = re.compile(r"^[6-9]\d{9}$")
_OTP_TTL_MINUTES = 5
_OTP_COOLDOWN_SECONDS = 30
_OTP_MAX_ATTEMPTS = 5


def _normalize_indian_phone(raw: str) -> str:
    digits = re.sub(r"\D", "", raw.strip())
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    if not _INDIAN_MOBILE_RE.match(digits):
        raise HTTPException(
            status_code=422,
            detail={
                "detail": "Enter a valid 10-digit Indian mobile number",
                "code": "INVALID_PHONE",
            },
        )
    return f"+91{digits}"


def _as_utc(dt: datetime) -> datetime:
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)


def _to_user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        phone_number=user.phone_number,
        full_name=user.full_name,
        preferred_lang=user.preferred_lang,
        preferred_channel=user.preferred_channel,
        persona_code=user.persona_code,
        profile_answers=user.profile_answers,
        created_at=user.created_at,
    )


@router.post("/signup", response_model=UserAuthResponse, status_code=201)
def signup(payload: UserSignupRequest, db: Annotated[Session, Depends(get_db)]):
    """Register a new citizen account with email and password."""
    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail={
                "detail": "An account with this email already exists",
                "code": "EMAIL_EXISTS",
            },
        )

    user = User(
        email=payload.email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        preferred_lang=payload.preferred_lang,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(
        subject=user.email, extra_claims={"role": "user", "uid": user.id}
    )
    return UserAuthResponse(access_token=token, user=_to_user_out(user))


@router.post("/login", response_model=UserAuthResponse)
def login(payload: UserLoginRequest, db: Annotated[Session, Depends(get_db)]):
    """Authenticate citizen account and return JWT access token + profile."""
    user = db.scalar(select(User).where(User.email == payload.email))
    if (
        user is None
        or not user.password_hash
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=401,
            detail={
                "detail": "Invalid email or password",
                "code": "INVALID_CREDENTIALS",
            },
        )

    token = create_access_token(
        subject=user.email or user.phone_number or str(user.id),
        extra_claims={"role": "user", "uid": user.id},
    )
    return UserAuthResponse(access_token=token, user=_to_user_out(user))


@router.post("/phone/request-otp")
def request_phone_otp(
    payload: PhoneOtpRequest, db: Annotated[Session, Depends(get_db)]
):
    """Generate and send a 6-digit OTP to a 10-digit Indian phone number."""
    phone = _normalize_indian_phone(payload.phone_number)
    now = datetime.now(UTC)

    latest = db.scalar(
        select(OtpCode).where(OtpCode.phone_number == phone).order_by(OtpCode.id.desc())
    )
    if latest is not None:
        elapsed = (now - _as_utc(latest.created_at)).total_seconds()
        if elapsed < _OTP_COOLDOWN_SECONDS:
            raise HTTPException(
                status_code=429,
                detail={
                    "detail": "Please wait before requesting another OTP",
                    "code": "OTP_COOLDOWN",
                },
            )

    otp_code = f"{secrets.randbelow(1_000_000):06d}"
    otp_row = OtpCode(
        phone_number=phone,
        code_hash=hash_password(otp_code),
        purpose=payload.purpose,
        expires_at=now + timedelta(minutes=_OTP_TTL_MINUTES),
        attempts=0,
        used=False,
        created_at=now,
    )
    db.add(otp_row)
    db.commit()

    sms_result = send_otp_sms(phone, otp_code)
    if sms_result.get("mode") == "dry_run":
        logger.info(
            "[DRY-RUN OTP] phone=%s otp=%s (read from server logs)", phone, otp_code
        )

    return {
        "sent": True,
        "phone_number": phone,
        "expires_in_seconds": _OTP_TTL_MINUTES * 60,
    }


@router.post("/phone/verify-otp", response_model=UserAuthResponse)
def verify_phone_otp(
    payload: PhoneOtpVerifyRequest, db: Annotated[Session, Depends(get_db)]
):
    """Verify a phone OTP and log in or register the citizen user."""
    phone = _normalize_indian_phone(payload.phone_number)
    now = datetime.now(UTC)

    otp_row = db.scalar(
        select(OtpCode)
        .where(OtpCode.phone_number == phone, OtpCode.used.is_(False))
        .order_by(OtpCode.id.desc())
    )
    if otp_row is None:
        raise HTTPException(
            status_code=401,
            detail={"detail": "Invalid or expired OTP", "code": "INVALID_OTP"},
        )

    if now > _as_utc(otp_row.expires_at):
        raise HTTPException(
            status_code=401,
            detail={"detail": "OTP has expired", "code": "OTP_EXPIRED"},
        )

    if otp_row.attempts >= _OTP_MAX_ATTEMPTS:
        raise HTTPException(
            status_code=429,
            detail={"detail": "Too many failed OTP attempts", "code": "OTP_LOCKED"},
        )

    if not verify_password(payload.otp_code.strip(), otp_row.code_hash):
        otp_row.attempts += 1
        db.commit()
        raise HTTPException(
            status_code=401,
            detail={"detail": "Invalid OTP code", "code": "INVALID_OTP"},
        )

    otp_row.used = True
    user = db.scalar(select(User).where(User.phone_number == phone))
    if user is None:
        user = User(
            phone_number=phone,
            full_name=(payload.full_name or "").strip() or phone,
            preferred_lang=payload.preferred_lang,
            preferred_channel="sms",
        )
        db.add(user)

    db.commit()
    db.refresh(user)

    token = create_access_token(
        subject=user.phone_number or user.email or str(user.id),
        extra_claims={"role": "user", "uid": user.id},
    )
    return UserAuthResponse(access_token=token, user=_to_user_out(user))


@router.get("/me", response_model=UserOut)
def read_me(current_user: Annotated[User, Depends(get_current_user)]):
    """Return the currently authenticated citizen user."""
    return _to_user_out(current_user)


@router.put("/profile", response_model=UserOut)
def update_profile(
    payload: UserProfileUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Validate and persist persona_code and profile_answers for the logged-in user."""
    persona = db.scalar(select(Persona).where(Persona.code == payload.persona_code))
    if persona is None:
        raise HTTPException(
            status_code=404,
            detail={
                "detail": f"Persona '{payload.persona_code}' not found",
                "code": "PERSONA_NOT_FOUND",
            },
        )

    attributes = db.scalars(select(Attribute)).all()
    attr_by_code = {a.code: a for a in attributes}
    cleaned_answers = _validate_answers(payload.profile_answers, attr_by_code)

    current_user.persona_code = persona.code
    current_user.profile_answers = cleaned_answers
    db.commit()
    db.refresh(current_user)
    return _to_user_out(current_user)


@router.delete("/profile", response_model=UserOut)
def clear_profile(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Clear the logged-in user's default saved profile without deleting history."""
    current_user.persona_code = None
    current_user.profile_answers = None
    db.commit()
    db.refresh(current_user)
    return _to_user_out(current_user)
