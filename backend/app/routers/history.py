"""Authenticated search history endpoints."""

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Persona, SearchHistory, User
from app.schemas import SearchHistoryCreate, SearchHistoryOut
from app.services.auth import get_current_user

router = APIRouter(prefix="/history", tags=["history"])


def _build_label(persona_name: str, answers: dict) -> str:
    parts = [persona_name]
    state = answers.get("state")
    if isinstance(state, str) and state.strip():
        parts.append(state.strip())
    age = answers.get("age")
    if age is not None and not isinstance(age, bool):
        age_str = (
            str(int(age)) if isinstance(age, float) and age.is_integer() else str(age)
        )
        parts.append(f"Age {age_str}")
    return " · ".join(parts)


def _to_out(entry: SearchHistory) -> SearchHistoryOut:
    return SearchHistoryOut(
        id=entry.id,
        persona_code=entry.persona_code,
        profile_answers=entry.profile_answers,
        match_count=entry.match_count,
        label=entry.label,
        created_at=entry.created_at,
    )


@router.get("", response_model=list[SearchHistoryOut])
def list_history(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Return the logged-in user's 20 most recent search history entries."""
    rows = db.scalars(
        select(SearchHistory)
        .where(SearchHistory.user_id == current_user.id)
        .order_by(SearchHistory.created_at.desc(), SearchHistory.id.desc())
        .limit(20)
    ).all()
    return [_to_out(row) for row in rows]


@router.post("", response_model=SearchHistoryOut, status_code=201)
def create_history(
    payload: SearchHistoryCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Save a search entry, updating the latest entry if identical instead of duplicating."""
    persona = db.scalar(select(Persona).where(Persona.code == payload.persona_code))
    if persona is None:
        raise HTTPException(
            status_code=404,
            detail={
                "detail": f"Persona '{payload.persona_code}' not found",
                "code": "PERSONA_NOT_FOUND",
            },
        )

    now = datetime.now(UTC)
    label = (payload.label or "").strip() or _build_label(
        persona.name_en, payload.profile_answers
    )

    latest = db.scalar(
        select(SearchHistory)
        .where(SearchHistory.user_id == current_user.id)
        .order_by(SearchHistory.created_at.desc(), SearchHistory.id.desc())
    )
    if (
        latest is not None
        and latest.persona_code == payload.persona_code
        and latest.profile_answers == payload.profile_answers
    ):
        latest.match_count = payload.match_count
        latest.label = label
        latest.created_at = now
        db.commit()
        db.refresh(latest)
        return _to_out(latest)

    entry = SearchHistory(
        user_id=current_user.id,
        persona_code=payload.persona_code,
        profile_answers=payload.profile_answers,
        match_count=payload.match_count,
        label=label,
        created_at=now,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return _to_out(entry)


@router.delete("/{history_id}", status_code=204)
def delete_history(
    history_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Delete a specific search history entry owned by the logged-in user."""
    entry = db.get(SearchHistory, history_id)
    if entry is None or entry.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail={"detail": "History entry not found", "code": "HISTORY_NOT_FOUND"},
        )
    db.delete(entry)
    db.commit()
