"""FastAPI shared dependencies including language validation and in-memory rate limiting."""

import time
from collections import defaultdict
from typing import Annotated

from fastapi import HTTPException, Query, Request

from app.config import SUPPORTED_LANGUAGES


def get_validated_lang(lang: Annotated[str, Query()] = "en") -> str:
    """Validate ?lang= against SUPPORTED_LANGUAGES, returning 422 on unsupported codes."""
    if lang not in SUPPORTED_LANGUAGES:
        raise HTTPException(
            status_code=422,
            detail={
                "detail": f"Unsupported language '{lang}'. Supported: {SUPPORTED_LANGUAGES}",
                "code": "UNSUPPORTED_LANGUAGE",
            },
        )
    return lang


class InMemoryRateLimiter:
    """Simple per-IP sliding-window rate limiter (in-memory; single-process only)."""

    def __init__(self, max_requests: int = 30, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, list[float]] = defaultdict(list)

    def reset(self) -> None:
        """Clear recorded hits (useful in tests)."""
        self._hits.clear()

    def check(self, request: Request) -> None:
        """Raise 429 if the client IP exceeds max_requests in window_seconds."""
        client_ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        cutoff = now - self.window_seconds
        recent = [ts for ts in self._hits[client_ip] if ts > cutoff]
        if len(recent) >= self.max_requests:
            self._hits[client_ip] = recent
            raise HTTPException(
                status_code=429,
                detail={
                    "detail": "Too many requests. Please try again later.",
                    "code": "RATE_LIMITED",
                },
            )
        recent.append(now)
        self._hits[client_ip] = recent


login_rate_limiter = InMemoryRateLimiter(max_requests=20, window_seconds=60)
reminder_rate_limiter = InMemoryRateLimiter(max_requests=20, window_seconds=60)
