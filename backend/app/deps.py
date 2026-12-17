"""FastAPI shared dependencies."""

from typing import Annotated

from fastapi import HTTPException, Query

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
