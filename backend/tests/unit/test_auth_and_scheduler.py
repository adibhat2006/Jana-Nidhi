"""Unit tests for auth hashing/JWT and reminder scheduler."""

from datetime import date, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db import Base
from app.models import Reminder, Scheme
from app.services.auth import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.services.scheduler import dispatch_due_reminders, get_due_reminders


def test_password_hashing_and_verification():
    hashed = hash_password("s3cr3t-pass!")
    assert "s3cr3t-pass!" not in hashed
    assert hashed.startswith("pbkdf2_sha256$")
    assert verify_password("s3cr3t-pass!", hashed) is True
    assert verify_password("wrong", hashed) is False
    assert verify_password("x", "invalid-format") is False


def test_jwt_create_decode_expired_and_tampered():
    token = create_access_token(
        "admin@example.org", expires_delta_seconds=60, now_ts=1000
    )
    payload = decode_access_token(token, now_ts=1030)
    assert payload["sub"] == "admin@example.org"

    with pytest.raises(ValueError, match="expired"):
        decode_access_token(token, now_ts=1060)

    header, body, sig = token.split(".")
    tampered = f"{header}.{body}.{'A' * len(sig)}"
    with pytest.raises(ValueError, match="signature"):
        decode_access_token(tampered, now_ts=1030)

    with pytest.raises(ValueError, match="Malformed"):
        decode_access_token("not-a-jwt", now_ts=1030)


def test_scheduler_due_reminders_and_idempotent_dispatch(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'sched.db'}")
    Session = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    today = date(2026, 12, 17)
    with Session() as db:
        s_due = Scheme(
            code="DUE",
            name_en="Due Scheme",
            name_kn="KN",
            description_en="D",
            description_kn="D",
            level="central",
            provider="P",
            benefit_type="cash",
            annual_benefit_value=1000,
            deadline_date=today + timedelta(days=3),
            is_rolling=False,
            difficulty=1,
            apply_url="https://example.org",
            is_active=True,
            is_sample=True,
        )
        s_far = Scheme(
            code="FAR",
            name_en="Far Scheme",
            name_kn="KN",
            description_en="D",
            description_kn="D",
            level="central",
            provider="P",
            benefit_type="cash",
            annual_benefit_value=1000,
            deadline_date=today + timedelta(days=20),
            is_rolling=False,
            difficulty=1,
            apply_url="https://example.org",
            is_active=True,
            is_sample=True,
        )
        s_rolling = Scheme(
            code="ROLL",
            name_en="Rolling Scheme",
            name_kn="KN",
            description_en="D",
            description_kn="D",
            level="central",
            provider="P",
            benefit_type="cash",
            annual_benefit_value=1000,
            deadline_date=None,
            is_rolling=True,
            difficulty=1,
            apply_url="https://example.org",
            is_active=True,
            is_sample=True,
        )
        db.add_all([s_due, s_far, s_rolling])
        db.flush()

        r1 = Reminder(
            email="u1@example.org",
            scheme_id=s_due.id,
            remind_on=today,
            channel="email",
            sent=False,
        )
        r2 = Reminder(
            email="u2@example.org",
            scheme_id=s_due.id,
            remind_on=today,
            channel="email",
            sent=False,
        )
        r_far = Reminder(
            email="u3@example.org",
            scheme_id=s_far.id,
            remind_on=today,
            channel="email",
            sent=False,
        )
        r_roll = Reminder(
            email="u4@example.org",
            scheme_id=s_rolling.id,
            remind_on=today,
            channel="email",
            sent=False,
        )
        db.add_all([r1, r2, r_far, r_roll])
        db.commit()

        due = get_due_reminders(db, days_ahead=7, today=today)
        assert [r.email for r in due] == ["u1@example.org", "u2@example.org"]

        # First dispatch: u1 fails, u2 succeeds -> scheduler does not crash
        sent_to = []

        def flaky_sender(to_email, _subj, _body):
            if to_email == "u1@example.org":
                raise RuntimeError("SMTP transient error")
            sent_to.append(to_email)
            return True

        count1 = dispatch_due_reminders(
            db, days_ahead=7, today=today, sender=flaky_sender
        )
        assert count1 == 1
        assert sent_to == ["u2@example.org"]

        # Second dispatch (u2 already sent -> not re-sent; u1 retried and succeeds)
        count2 = dispatch_due_reminders(
            db,
            days_ahead=7,
            today=today,
            sender=lambda to, s, b: sent_to.append(to) is None,
        )
        assert count2 == 1
        assert sent_to == ["u2@example.org", "u1@example.org"]

        # Third dispatch: idempotent 0
        assert dispatch_due_reminders(db, days_ahead=7, today=today) == 0

    engine.dispose()


def test_run_due_reminders_once_dry_run_and_lifespan_skips_in_test(
    tmp_path, monkeypatch, caplog
):
    from fastapi.testclient import TestClient

    from app import main as app_main
    from app.services import scheduler as sched_mod

    engine = create_engine(f"sqlite:///{tmp_path / 'once.db'}")
    TestSession = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestSession() as db:
        scheme = Scheme(
            code="ONCE",
            name_en="Once Scheme",
            name_kn="KN",
            description_en="D",
            description_kn="D",
            level="central",
            provider="P",
            benefit_type="cash",
            annual_benefit_value=1000,
            deadline_date=date.today() + timedelta(days=2),
            is_rolling=False,
            difficulty=1,
            apply_url="https://example.org",
            is_active=True,
            is_sample=False,
        )
        db.add(scheme)
        db.flush()
        db.add(
            Reminder(
                email="citizen@example.org",
                scheme_id=scheme.id,
                remind_on=date.today(),
                channel="email",
                sent=False,
            )
        )
        db.commit()

    monkeypatch.setattr(sched_mod, "SessionLocal", TestSession)
    with caplog.at_level("INFO", logger="jana_nidhi.email"):
        assert sched_mod.run_due_reminders_once(days_ahead=7) == 1
    assert "DRY-RUN EMAIL" in caplog.text
    # Second run is idempotent -> 0
    assert sched_mod.run_due_reminders_once(days_ahead=7) == 0

    # Lifespan must not start scheduler when settings.env == "test"
    called = []
    monkeypatch.setattr(
        app_main, "start_reminder_scheduler", lambda *a, **kw: called.append(True)
    )
    with TestClient(app_main.app):
        pass
    assert called == []

    engine.dispose()
