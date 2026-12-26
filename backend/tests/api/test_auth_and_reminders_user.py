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
