"""Deadline reminder selection and idempotent dispatch."""

import asyncio
import logging
from collections.abc import Callable
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models import Reminder, Scheme, User
from app.services.email import send_email
from app.services.sms import send_reminder_sms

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
        user = db.get(User, reminder.user_id) if reminder.user_id is not None else None
        use_sms = (
            reminder.channel == "sms"
            or (user is not None and user.preferred_channel == "sms")
            or (reminder.phone_number and not reminder.email)
        )
        try:
            if use_sms:
                target_phone = reminder.phone_number or (
                    user.phone_number if user is not None else None
                )
                if not target_phone:
                    continue
                res = send_reminder_sms(
                    target_phone, scheme.name_en, str(scheme.deadline_date)
                )
                ok = bool(res.get("sent"))
            else:
                if not reminder.email:
                    continue
                subject = f"Jana-Nidhi Reminder: {scheme.name_en}"
                body = (
                    f"The application deadline for {scheme.name_en} is {scheme.deadline_date}.\n"
                    f"Visit: {scheme.apply_url}"
                )
                ok = sender(reminder.email, subject, body)
            if ok:
                reminder.sent = True
                sent_count += 1
        except Exception as exc:  # noqa: BLE001
            logger.warning("Failed to send reminder id=%s: %s", reminder.id, exc)

    db.commit()
    return sent_count


def run_due_reminders_once(days_ahead: int = 7) -> int:
    """Open a fresh DB session, dispatch due reminders, and close safely."""
    db = SessionLocal()
    try:
        return dispatch_due_reminders(db, days_ahead=days_ahead)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Scheduled reminder check failed: %s", exc)
        return 0
    finally:
        db.close()


async def reminder_scheduler_loop(
    stop_event: asyncio.Event,
    interval_seconds: int = 3600,
    days_ahead: int = 7,
) -> None:
    """Periodically check and dispatch due reminders until stop_event is set."""
    while not stop_event.is_set():
        await asyncio.to_thread(run_due_reminders_once, days_ahead)
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=interval_seconds)
        except TimeoutError:
            continue


def start_reminder_scheduler(
    interval_seconds: int = 3600,
    days_ahead: int = 7,
) -> tuple[asyncio.Event, asyncio.Task[None]]:
    """Start the background reminder scheduler task on the active event loop."""
    stop_event = asyncio.Event()
    task = asyncio.create_task(
        reminder_scheduler_loop(
            stop_event,
            interval_seconds=interval_seconds,
            days_ahead=days_ahead,
        )
    )
    return stop_event, task


async def stop_reminder_scheduler(
    stop_event: asyncio.Event,
    task: asyncio.Task[None],
) -> None:
    """Signal the scheduler loop to stop and await clean task shutdown."""
    stop_event.set()
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
