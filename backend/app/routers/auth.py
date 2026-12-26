"""Citizen email signup, login, and profile endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.schemas import (
    UserAuthResponse,
    UserLoginRequest,
    UserOut,
    UserSignupRequest,
)
from app.services.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


def _to_user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        preferred_lang=user.preferred_lang,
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
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail={
                "detail": "Invalid email or password",
                "code": "INVALID_CREDENTIALS",
            },
        )

    token = create_access_token(
        subject=user.email, extra_claims={"role": "user", "uid": user.id}
    )
    return UserAuthResponse(access_token=token, user=_to_user_out(user))


@router.get("/me", response_model=UserOut)
def read_me(current_user: Annotated[User, Depends(get_current_user)]):
    """Return the currently authenticated citizen user."""
    return _to_user_out(current_user)
