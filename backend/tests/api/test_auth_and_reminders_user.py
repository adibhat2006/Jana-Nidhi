"""API tests for citizen email signup/login, /auth/me, /reminders/me, and email dispatch."""

from datetime import date, timedelta

from app.config import settings
from app.models import Admin, Scheme
from app.services.auth import hash_password


def test_auth_signup_login_me_and_errors(seeded_client):
    client, _ = seeded_client

    # Signup
    res = client.post(
        "/auth/signup",
        json={
            "email": "Citizen@Example.org",
            "full_name": "Asha Kumari",
            "password": "secret123",
            "preferred_lang": "kn",
        },
    )
    assert res.status_code == 201
    body = res.json()
    assert body["user"]["email"] == "citizen@example.org"
    assert body["user"]["full_name"] == "Asha Kumari"
    assert body["user"]["preferred_lang"] == "kn"
    token = body["access_token"]

    # Duplicate email -> 409
    dup = client.post(
        "/auth/signup",
        json={
            "email": "citizen@example.org",
            "full_name": "Asha 2",
            "password": "secret123",
        },
    )
    assert dup.status_code == 409

    # Login success
    login_ok = client.post(
        "/auth/login",
        json={"email": "citizen@example.org", "password": "secret123"},
    )
    assert login_ok.status_code == 200
    assert login_ok.json()["user"]["email"] == "citizen@example.org"

    # Invalid password -> 401
    login_bad = client.post(
        "/auth/login",
        json={"email": "citizen@example.org", "password": "wrongpassword"},
    )
    assert login_bad.status_code == 401

    # /auth/me authenticated vs unauthenticated
    assert client.get("/auth/me").status_code == 401
    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "citizen@example.org"


def test_user_reminders_save_list_delete_and_dispatch(seeded_client, caplog):
    client, SessionLocal = seeded_client

    # Pick a scheme with a deadline within 7 days for dispatch testing
    with SessionLocal() as db:
        if db.query(Admin).filter(Admin.email == settings.admin_email).first() is None:
            db.add(
                Admin(
                    email=settings.admin_email,
                    password_hash=hash_password(settings.admin_password),
                )
            )
        scheme = db.query(Scheme).filter(Scheme.code == "SMP_STU_MERIT").first()
        assert scheme is not None
        scheme.is_rolling = False
        scheme.deadline_date = date.today() + timedelta(days=3)
        scheme_id = scheme.id
        db.commit()

    # Sign up user
    signup = client.post(
        "/auth/signup",
        json={
            "email": "remuser@example.org",
            "full_name": "Ravi",
            "password": "password123",
        },
    )
    token = signup.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Save reminder as logged-in user (omitting email uses account email)
    with caplog.at_level("INFO", logger="jana_nidhi.email"):
        rem = client.post("/reminders", json={"scheme_id": scheme_id}, headers=headers)
    assert rem.status_code == 201
    rem_data = rem.json()
    assert rem_data["email"] == "remuser@example.org"
    assert rem_data["user_id"] is not None
    assert "DRY-RUN EMAIL" in caplog.text

    # List /reminders/me
    my_list = client.get("/reminders/me", headers=headers)
    assert my_list.status_code == 200
    items = my_list.json()
    assert len(items) == 1
    assert items[0]["scheme_code"] == "SMP_STU_MERIT"

    # Admin-protected /reminders/dispatch-due
    assert client.post("/reminders/dispatch-due").status_code == 401
    admin_login = client.post(
        "/admin/login",
        json={"email": settings.admin_email, "password": settings.admin_password},
    )
    admin_token = admin_login.json()["access_token"]
    dispatched = client.post(
        "/reminders/dispatch-due",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert dispatched.status_code == 200
    assert dispatched.json()["dispatched"] == 1

    # Unsubscribe / delete reminder
    del_res = client.delete(f"/reminders/{rem_data['id']}", headers=headers)
    assert del_res.status_code == 204
    assert client.get("/reminders/me", headers=headers).json() == []


def test_put_auth_profile_persistence_and_validation(seeded_client):
    client, _ = seeded_client

    # Unauthenticated -> 401
    assert (
        client.put(
            "/auth/profile",
            json={"persona_code": "student", "profile_answers": {}},
        ).status_code
        == 401
    )

    signup = client.post(
        "/auth/signup",
        json={
            "email": "profile@example.org",
            "full_name": "Meera",
            "password": "password123",
        },
    )
    token = signup.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Unknown persona -> 404
    assert (
        client.put(
            "/auth/profile",
            json={"persona_code": "alien", "profile_answers": {}},
            headers=headers,
        ).status_code
        == 404
    )

    # Invalid attribute -> 422
    assert (
        client.put(
            "/auth/profile",
            json={"persona_code": "student", "profile_answers": {"bad_field": 1}},
            headers=headers,
        ).status_code
        == 422
    )

    # Valid save
    res = client.put(
        "/auth/profile",
        json={
            "persona_code": "student",
            "profile_answers": {"age": "20", "state": "KA"},
        },
        headers=headers,
    )
    assert res.status_code == 200
    body = res.json()
    assert body["persona_code"] == "student"
    assert body["profile_answers"] == {"age": 20.0, "state": "KA"}

    # GET /auth/me reflects saved profile
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["persona_code"] == "student"
    assert me.json()["profile_answers"] == {"age": 20.0, "state": "KA"}

    # DELETE /auth/profile clears default profile
    cleared = client.delete("/auth/profile", headers=headers)
    assert cleared.status_code == 200
    assert cleared.json()["persona_code"] is None
    assert cleared.json()["profile_answers"] is None


def test_phone_otp_signup_verify_errors_and_sms_reminder_dispatch(
    seeded_client, caplog
):
    from datetime import UTC, datetime

    from app.models import OtpCode

    client, SessionLocal = seeded_client

    # Invalid phone -> 422
    assert (
        client.post(
            "/auth/phone/request-otp", json={"phone_number": "12345"}
        ).status_code
        == 422
    )

    # Request OTP in dry-run mode
    with caplog.at_level("INFO", logger="jana_nidhi.auth"):
        req_res = client.post(
            "/auth/phone/request-otp",
            json={"phone_number": "9876543210", "purpose": "signup"},
        )
    assert req_res.status_code == 200
    assert req_res.json()["phone_number"] == "+919876543210"
    assert "DRY-RUN OTP" in caplog.text

    # Extract OTP from log for verification
    otp_line = [line for line in caplog.text.splitlines() if "otp=" in line][-1]
    otp_code = otp_line.split("otp=")[1].split()[0]

    # Cooldown within 30s -> 429
    assert (
        client.post(
            "/auth/phone/request-otp", json={"phone_number": "+919876543210"}
        ).status_code
        == 429
    )

    # Wrong OTP -> 401
    assert (
        client.post(
            "/auth/phone/verify-otp",
            json={"phone_number": "9876543210", "otp_code": "000000"},
        ).status_code
        == 401
    )

    # Valid OTP -> creates phone-only user with preferred_channel="sms"
    ver_res = client.post(
        "/auth/phone/verify-otp",
        json={
            "phone_number": "9876543210",
            "otp_code": otp_code,
            "full_name": "Ramesh Farmer",
            "preferred_lang": "kn",
        },
    )
    assert ver_res.status_code == 200
    ver_body = ver_res.json()
    assert ver_body["user"]["phone_number"] == "+919876543210"
    assert ver_body["user"]["email"] is None
    assert ver_body["user"]["preferred_channel"] == "sms"
    token = ver_body["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # /auth/me works for phone-only user
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["phone_number"] == "+919876543210"
    assert me.json()["preferred_channel"] == "sms"

    # Expired OTP -> 401
    with SessionLocal() as db:
        scheme = db.query(Scheme).filter(Scheme.code == "SMP_STU_MERIT").first()
        assert scheme is not None
        scheme.is_rolling = False
        scheme.deadline_date = date.today() + timedelta(days=3)
        scheme_id = scheme.id
        if db.query(Admin).filter(Admin.email == settings.admin_email).first() is None:
            db.add(
                Admin(
                    email=settings.admin_email,
                    password_hash=hash_password(settings.admin_password),
                )
            )
        otp_row = db.query(OtpCode).order_by(OtpCode.id.desc()).first()
        otp_row.used = False
        otp_row.expires_at = datetime.now(UTC) - timedelta(minutes=1)
        db.commit()

    assert (
        client.post(
            "/auth/phone/verify-otp",
            json={"phone_number": "9876543210", "otp_code": otp_code},
        ).status_code
        == 401
    )

    # Phone-only user saves reminder -> channel="sms" & SMS dry-run dispatch
    with caplog.at_level("INFO", logger="jana_nidhi.sms"):
        rem = client.post("/reminders", json={"scheme_id": scheme_id}, headers=headers)
        assert rem.status_code == 201
        assert rem.json()["channel"] == "sms"
        assert rem.json()["phone_number"] == "+919876543210"
        assert "[DRY-RUN SMS]" in caplog.text

        admin_tok = client.post(
            "/admin/login",
            json={"email": settings.admin_email, "password": settings.admin_password},
        ).json()["access_token"]
        disp = client.post(
            "/reminders/dispatch-due",
            headers={"Authorization": f"Bearer {admin_tok}"},
        )
        assert disp.status_code == 200
        assert disp.json()["dispatched"] == 1
