"""Deadline reminder selection and idempotent dispatch."""

import logging
from collections.abc import Callable
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Reminder, Scheme
from app.services.email import send_email

logger = logging.getLogger("jana_nidhi.scheduler")


def get_due_reminders(
    db: Session,
    days_ahead: int = 7,
    today: date | None = None,
) -> list[Reminder]:
    """Return unsent reminders for active, non-rolling schemes due within days_ahead."""
    ref_date = today or date.today()
    cutoff = ref_date + timedelta(days=days_ahead)

    reminders = db.scalars(
        select(Reminder)
        .join(Scheme, Reminder.scheme_id == Scheme.id)
        .where(
            Reminder.sent.is_(False),
            Scheme.is_active.is_(True),
            Scheme.is_rolling.is_(False),
            Scheme.deadline_date.is_not(None),
            Scheme.deadline_date >= ref_date,
            Scheme.deadline_date <= cutoff,
        )
        .order_by(Reminder.id)
    ).all()
    return list(reminders)


def dispatch_due_reminders(
    db: Session,
    days_ahead: int = 7,
    today: date | None = None,
    sender: Callable[[str, str, str], bool] = send_email,
) -> int:
    """Dispatch due reminders idempotently; individual failures do not crash the batch."""
    due = get_due_reminders(db, days_ahead=days_ahead, today=today)
    sent_count = 0

    for reminder in due:
        scheme = db.get(Scheme, reminder.scheme_id)
        if scheme is None:
            continue
        subject = f"Jana-Nidhi Reminder: {scheme.name_en}"
        body = (
            f"The application deadline for {scheme.name_en} is {scheme.deadline_date}.\n"
            f"Visit: {scheme.apply_url}"
        )
        try:
            ok = sender(reminder.email, subject, body)
            if ok:
                reminder.sent = True
                sent_count += 1
        except Exception as exc:  # noqa: BLE001
            logger.warning("Failed to send reminder id=%s: %s", reminder.id, exc)

    db.commit()
    return sent_count
