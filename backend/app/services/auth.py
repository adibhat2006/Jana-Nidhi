"""Admin password hashing, HS256 JWT tokens, and FastAPI auth dependency."""

import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Annotated, Any

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import Admin, User

_EPHEMERAL_DEV_SECRET = secrets.token_urlsafe(32)
_bearer_scheme = HTTPBearer(auto_error=False)


def _get_jwt_secret() -> bytes:
    secret = settings.jwt_secret.strip() or _EPHEMERAL_DEV_SECRET
    return secret.encode("utf-8")


def hash_password(password: str) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256 with a random 16-byte salt."""
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return f"pbkdf2_sha256${base64.b64encode(salt).decode()}${base64.b64encode(dk).decode()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored PBKDF2-HMAC-SHA256 hash."""
    try:
        scheme, salt_b64, dk_b64 = stored_hash.split("$", 2)
        if scheme != "pbkdf2_sha256":
            return False
        salt = base64.b64decode(salt_b64)
        expected_dk = base64.b64decode(dk_b64)
    except (ValueError, TypeError):
        return False

    actual_dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 120_000)
    return hmac.compare_digest(actual_dk, expected_dk)


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


def create_access_token(
    subject: str,
    expires_delta_seconds: int | None = None,
    now_ts: int | None = None,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    """Create a signed HS256 JWT access token."""
    issued_at = int(time.time()) if now_ts is None else now_ts
    ttl = (
        expires_delta_seconds
        if expires_delta_seconds is not None
        else settings.jwt_expire_minutes * 60
    )
    header = {"alg": "HS256", "typ": "JWT"}
    payload: dict[str, Any] = {
        "sub": subject,
        "iat": issued_at,
        "exp": issued_at + ttl,
    }
    if extra_claims:
        payload.update(extra_claims)

    header_b64 = _b64url_encode(
        json.dumps(header, separators=(",", ":")).encode("utf-8")
    )
    payload_b64 = _b64url_encode(
        json.dumps(payload, separators=(",", ":")).encode("utf-8")
    )
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    sig = hmac.new(_get_jwt_secret(), signing_input, hashlib.sha256).digest()
    return f"{header_b64}.{payload_b64}.{_b64url_encode(sig)}"


def decode_access_token(token: str, now_ts: int | None = None) -> dict[str, Any]:
    """Verify HS256 signature and expiration of a JWT token."""
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Malformed token")

    header_b64, payload_b64, sig_b64 = parts
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    expected_sig = hmac.new(_get_jwt_secret(), signing_input, hashlib.sha256).digest()
    try:
        actual_sig = _b64url_decode(sig_b64)
    except Exception as exc:
        raise ValueError("Invalid signature encoding") from exc

    if not hmac.compare_digest(actual_sig, expected_sig):
        raise ValueError("Invalid token signature")

    try:
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except Exception as exc:
        raise ValueError("Invalid token payload") from exc

    current_ts = int(time.time()) if now_ts is None else now_ts
    exp = payload.get("exp")
    if not isinstance(exp, (int, float)) or current_ts >= exp:
        raise ValueError("Token expired")

    if not payload.get("sub"):
        raise ValueError("Missing subject")
    return payload


def get_current_admin(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)
    ],
    db: Annotated[Session, Depends(get_db)],
) -> Admin:
    """FastAPI dependency returning the authenticated Admin or raising 401."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail={"detail": "Not authenticated", "code": "NOT_AUTHENTICATED"},
        )
    try:
        payload = decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise HTTPException(
            status_code=401,
            detail={"detail": str(exc), "code": "INVALID_TOKEN"},
        ) from exc

    admin = db.scalar(select(Admin).where(Admin.email == payload["sub"]))
    if admin is None:
        raise HTTPException(
            status_code=401,
            detail={"detail": "Admin account not found", "code": "INVALID_TOKEN"},
        )
    return admin


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)
    ],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    """FastAPI dependency returning the authenticated citizen User or raising 401."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail={"detail": "Not authenticated", "code": "NOT_AUTHENTICATED"},
        )
    try:
        payload = decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise HTTPException(
            status_code=401,
            detail={"detail": str(exc), "code": "INVALID_TOKEN"},
        ) from exc

    uid = payload.get("uid")
    user = db.get(User, uid) if isinstance(uid, int) else None
    if user is None:
        user = db.scalar(
            select(User).where(
                or_(User.email == payload["sub"], User.phone_number == payload["sub"])
            )
        )
    if user is None:
        raise HTTPException(
            status_code=401,
            detail={"detail": "User account not found", "code": "INVALID_TOKEN"},
        )
    return user


def get_optional_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)
    ],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    """Return authenticated citizen User when a valid bearer token is provided, else None."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        return None
    try:
        payload = decode_access_token(credentials.credentials)
    except ValueError:
        return None
    uid = payload.get("uid")
    user = db.get(User, uid) if isinstance(uid, int) else None
    if user is not None:
        return user
    return db.scalar(
        select(User).where(
            or_(User.email == payload["sub"], User.phone_number == payload["sub"])
        )
    )
