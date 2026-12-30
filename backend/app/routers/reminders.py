"""Citizen deadline reminder subscription endpoints."""

import logging
from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.db import get_db
from app.deps import get_validated_lang, reminder_rate_limiter
from app.models import Admin, Reminder, Scheme, User, pick_translation
from app.schemas import MyReminderOut, ReminderCreate, ReminderOut
from app.services.auth import (
    get_current_admin,
    get_current_user,
    get_optional_current_user,
)
from app.services.email import send_email
from app.services.scheduler import dispatch_due_reminders
from app.services.sms import send_reminder_sms

logger = logging.getLogger("jana_nidhi.reminders")

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.post("", response_model=ReminderOut, status_code=201)
def create_reminder(
    payload: ReminderCreate,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User | None, Depends(get_optional_current_user)] = None,
):
    """Subscribe a citizen email (or logged-in user) to a scheme deadline reminder."""
    reminder_rate_limiter.check(request)

    target_email = payload.email or (
        current_user.email if current_user is not None else None
    )
    target_phone = payload.phone_number or (
        current_user.phone_number if current_user is not None else None
    )

    if (
        current_user is not None
        and current_user.preferred_channel == "sms"
        and target_phone
    ):
        channel = "sms"
    elif target_email:
        channel = (
            payload.channel if (payload.channel == "sms" and target_phone) else "email"
        )
    elif target_phone:
        channel = "sms"
    else:
        raise HTTPException(
            status_code=422,
            detail={
                "detail": "Email address or phone number is required",
                "code": "CONTACT_REQUIRED",
            },
        )

    scheme = db.get(Scheme, payload.scheme_id)
    if scheme is None:
        raise HTTPException(
            status_code=404,
            detail={
                "detail": f"Scheme '{payload.scheme_id}' not found",
                "code": "SCHEME_NOT_FOUND",
            },
        )

    dup_filters = [
        Reminder.scheme_id == payload.scheme_id,
        Reminder.sent.is_(False),
    ]
    if channel == "sms":
        dup_filters.append(Reminder.phone_number == target_phone)
    else:
        dup_filters.append(Reminder.email == target_email)

    existing = db.scalar(select(Reminder).where(*dup_filters))
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail={
                "detail": "An active reminder for this scheme already exists",
                "code": "DUPLICATE_REMINDER",
            },
        )

    default_remind_on = (
        scheme.deadline_date - timedelta(days=7)
        if scheme.deadline_date is not None
        else date.today()
    )
    reminder = Reminder(
        user_id=current_user.id if current_user is not None else None,
        email=target_email if channel == "email" else None,
        phone_number=target_phone if channel == "sms" else None,
        scheme_id=payload.scheme_id,
        remind_on=payload.remind_on or default_remind_on,
        channel=channel,
        sent=False,
    )
    db.add(reminder)
    db.commit()
    db.refresh(reminder)

    deadline_str = (
        str(scheme.deadline_date)
        if scheme.deadline_date is not None and not scheme.is_rolling
        else "Rolling / Open"
    )
    portal_url = scheme.source_url or scheme.apply_url
    try:
        if channel == "sms" and target_phone:
            send_reminder_sms(target_phone, scheme.name_en, deadline_str)
        elif target_email:
            subject = f"Jana-Nidhi Reminder Saved: {scheme.name_en}"
            body_text = (
                f"You have subscribed to a deadline reminder for {scheme.name_en}.\n"
                f"Deadline: {deadline_str}\n"
                f"Official link: {portal_url}\n"
            )
            send_email(target_email, subject, body_text)
    except Exception as exc:  # noqa: BLE001
        logger.warning(
            "Confirmation notification failed for reminder id=%s: %s", reminder.id, exc
        )

    return ReminderOut(
        id=reminder.id,
        user_id=reminder.user_id,
        email=reminder.email,
        phone_number=reminder.phone_number,
        scheme_id=reminder.scheme_id,
        remind_on=reminder.remind_on,
        channel=reminder.channel,
        sent=reminder.sent,
    )


@router.get("/me", response_model=list[MyReminderOut])
def list_my_reminders(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    lang: Annotated[str, Depends(get_validated_lang)],
):
    """List saved reminders for the currently authenticated user."""
    contact_filters = [Reminder.user_id == current_user.id]
    if current_user.email:
        contact_filters.append(Reminder.email == current_user.email)
    if current_user.phone_number:
        contact_filters.append(Reminder.phone_number == current_user.phone_number)

    reminders = db.scalars(
        select(Reminder)
        .where(or_(*contact_filters))
        .order_by(Reminder.remind_on.asc(), Reminder.id.desc())
    ).all()

    scheme_ids = {r.scheme_id for r in reminders}
    schemes_by_id: dict[int, Scheme] = {}
    if scheme_ids:
        schemes = (
            db.scalars(
                select(Scheme)
                .options(joinedload(Scheme.translations))
                .where(Scheme.id.in_(scheme_ids))
            )
            .unique()
            .all()
        )
        schemes_by_id = {s.id: s for s in schemes}

    out: list[MyReminderOut] = []
    for r in reminders:
        s = schemes_by_id.get(r.scheme_id)
        if s is None:
            continue
        tr = pick_translation(s.translations, lang)
        out.append(
            MyReminderOut(
                id=r.id,
                scheme_id=s.id,
                scheme_code=s.code,
                scheme_name=tr.name if tr else s.name_en,
                deadline_date=s.deadline_date,
                is_rolling=s.is_rolling,
                source_url=s.source_url,
                apply_url=s.apply_url,
                email=r.email,
                phone_number=r.phone_number,
                channel=r.channel,
                remind_on=r.remind_on,
                sent=r.sent,
            )
        )
    return out


@router.delete("/{reminder_id}", status_code=204)
def delete_my_reminder(
    reminder_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Unsubscribe / delete a reminder belonging to the authenticated user."""
    reminder = db.get(Reminder, reminder_id)
    owns_email = bool(
        current_user.email and reminder and reminder.email == current_user.email
    )
    owns_phone = bool(
        current_user.phone_number
        and reminder
        and reminder.phone_number == current_user.phone_number
    )
    if reminder is None or (
        reminder.user_id != current_user.id and not owns_email and not owns_phone
    ):
        raise HTTPException(
            status_code=404,
            detail={"detail": "Reminder not found", "code": "REMINDER_NOT_FOUND"},
        )
    db.delete(reminder)
    db.commit()


@router.post("/dispatch-due")
def dispatch_due(
    _admin: Annotated[Admin, Depends(get_current_admin)],
    db: Annotated[Session, Depends(get_db)],
    days_ahead: int = 7,
):
    """Admin-protected endpoint to dispatch reminders due within `days_ahead` days."""
    count = dispatch_due_reminders(db, days_ahead=days_ahead)
    return {"dispatched": count}
