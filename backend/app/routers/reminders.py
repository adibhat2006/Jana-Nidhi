"""Citizen deadline reminder subscription endpoints."""

from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import reminder_rate_limiter
from app.models import Reminder, Scheme
from app.schemas import ReminderCreate, ReminderOut

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.post("", response_model=ReminderOut, status_code=201)
def create_reminder(
    payload: ReminderCreate,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    """Subscribe a citizen email to a scheme deadline reminder."""
    reminder_rate_limiter.check(request)

    scheme = db.get(Scheme, payload.scheme_id)
    if scheme is None:
        raise HTTPException(
            status_code=404,
            detail={
                "detail": f"Scheme '{payload.scheme_id}' not found",
                "code": "SCHEME_NOT_FOUND",
            },
        )

    existing = db.scalar(
        select(Reminder).where(
            Reminder.email == payload.email,
            Reminder.scheme_id == payload.scheme_id,
            Reminder.sent.is_(False),
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail={
                "detail": "An active reminder for this email and scheme already exists",
                "code": "DUPLICATE_REMINDER",
            },
        )

    default_remind_on = (
        scheme.deadline_date - timedelta(days=7)
        if scheme.deadline_date is not None
        else date.today()
    )
    reminder = Reminder(
        email=payload.email,
        scheme_id=payload.scheme_id,
        remind_on=payload.remind_on or default_remind_on,
        channel=payload.channel,
        sent=False,
    )
    db.add(reminder)
    db.commit()
    db.refresh(reminder)
    return ReminderOut(
        id=reminder.id,
        email=reminder.email,
        scheme_id=reminder.scheme_id,
        remind_on=reminder.remind_on,
        channel=reminder.channel,
        sent=reminder.sent,
    )
