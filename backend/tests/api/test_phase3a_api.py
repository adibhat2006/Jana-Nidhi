"""API tests for Phase 3A: Admin auth, CRUD, rule validation, and Reminders."""

from datetime import date

import pytest

from app.deps import login_rate_limiter, reminder_rate_limiter
from app.main import app
from app.models import Admin
from app.services.auth import create_access_token, hash_password


@pytest.fixture()
def admin_client(seeded_client):
    client, session_factory = seeded_client
    login_rate_limiter.reset()
    reminder_rate_limiter.reset()
    with session_factory() as db:
        db.add(
            Admin(
                email="admin@example.org", password_hash=hash_password("TestPass123!")
            )
        )
        db.commit()
    return client


def _login(client) -> str:
    res = client.post(
        "/admin/login",
        json={"email": "admin@example.org", "password": "TestPass123!"},
    )
    assert res.status_code == 200
    return res.json()["access_token"]


def test_every_protected_admin_route_returns_401_without_token(admin_client):
    protected_routes = []
    for path, methods_dict in app.openapi()["paths"].items():
        if path.startswith("/admin") and path != "/admin/login":
            for method in methods_dict:
                if method.upper() in {"GET", "POST", "PUT", "DELETE", "PATCH"}:
                    protected_routes.append(
                        (
                            method.upper(),
                            path.replace("{scheme_id}", "1").replace("{rule_id}", "1"),
                        )
                    )

    assert len(protected_routes) >= 8
    for method, path in protected_routes:
        res = admin_client.request(method, path)
        assert (
            res.status_code == 401
        ), f"{method} {path} returned {res.status_code} instead of 401"


def test_admin_login_and_invalid_tokens(admin_client):
    bad = admin_client.post(
        "/admin/login", json={"email": "admin@example.org", "password": "wrong"}
    )
    assert bad.status_code == 401

    expired = create_access_token("admin@example.org", expires_delta_seconds=-10)
    assert (
        admin_client.get(
            "/admin/schemes", headers={"Authorization": f"Bearer {expired}"}
        ).status_code
        == 401
    )

    tampered = create_access_token("admin@example.org") + "tamper"
    assert (
        admin_client.get(
            "/admin/schemes", headers={"Authorization": f"Bearer {tampered}"}
        ).status_code
        == 401
    )


def test_admin_crud_verify_rules_and_live_match(admin_client):
    token = _login(admin_client)
    headers = {"Authorization": f"Bearer {token}"}

    # List schemes
    list_res = admin_client.get("/admin/schemes", headers=headers)
    assert list_res.status_code == 200
    assert len(list_res.json()) == 14

    # Create scheme with rule -> must appear in POST /match immediately
    create_res = admin_client.post(
        "/admin/schemes",
        headers=headers,
        json={
            "code": "CUSTOM_NEW_SCHEME",
            "name_en": "Custom New Grant",
            "name_kn": "ಕಸ್ಟಮ್ ಹೊಸ ಅನುದಾನ",
            "description_en": "Created via Admin API",
            "description_kn": "ಅಡ್ಮಿನ್ API ಮೂಲಕ ರಚಿಸಲಾಗಿದೆ",
            "level": "state",
            "state_code": "KA",
            "provider": "Test Dept",
            "benefit_type": "cash",
            "annual_benefit_value": 12000,
            "is_rolling": True,
            "difficulty": 2,
            "apply_url": "https://example.org/custom",
            "is_active": True,
            "is_sample": True,
            "persona_codes": ["general"],
            "rules": [
                {
                    "group_no": 1,
                    "attribute_code": "age",
                    "operator": "gte",
                    "value": 25,
                    "reason_en": "Age is 25 or above",
                    "reason_kn": "ವಯಸ್ಸು 25 ಅಥವಾ ಹೆಚ್ಚು",
                }
            ],
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()
    scheme_id = created["id"]
    assert created["rule_count"] == 1

    match_res = admin_client.post(
        "/match",
        json={
            "persona": "general",
            "lang": "en",
            "answers": {"age": 30, "state": "KA"},
        },
    )
    assert match_res.status_code == 200
    assert "CUSTOM_NEW_SCHEME" in {s["code"] for s in match_res.json()["eligible"]}

    # Update scheme
    upd_res = admin_client.put(
        f"/admin/schemes/{scheme_id}",
        headers=headers,
        json={
            "annual_benefit_value": 15000,
            "source_url": "https://example.org/source",
        },
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["annual_benefit_value"] == 15000

    # Verify scheme
    ver_res = admin_client.post(
        f"/admin/schemes/{scheme_id}/verify",
        headers=headers,
        json={"is_sample": False},
    )
    assert ver_res.status_code == 200
    assert ver_res.json()["last_verified_on"] == date.today().isoformat()
    assert ver_res.json()["is_sample"] is False

    # Add and delete rule
    rule_res = admin_client.post(
        f"/admin/schemes/{scheme_id}/rules",
        headers=headers,
        json={
            "group_no": 1,
            "attribute_code": "is_bpl",
            "operator": "eq",
            "value": True,
            "reason_en": "BPL required",
            "reason_kn": "ಬಿಪಿಎಲ್ ಅಗತ್ಯ",
        },
    )
    assert rule_res.status_code == 201
    rule_id = rule_res.json()["id"]

    del_rule_res = admin_client.delete(f"/admin/rules/{rule_id}", headers=headers)
    assert del_rule_res.status_code == 204

    # Documents endpoints
    docs_res = admin_client.get("/admin/documents", headers=headers)
    assert docs_res.status_code == 200
    assert len(docs_res.json()) >= 5

    # Delete scheme
    del_res = admin_client.delete(f"/admin/schemes/{scheme_id}", headers=headers)
    assert del_res.status_code == 204


@pytest.mark.parametrize(
    "bad_rule",
    [
        # Bad operator for boolean
        {
            "group_no": 1,
            "attribute_code": "is_bpl",
            "operator": "lt",
            "value": 1,
            "reason_en": "r",
            "reason_kn": "r",
        },
        # between without 2 items
        {
            "group_no": 1,
            "attribute_code": "age",
            "operator": "between",
            "value": [18],
            "reason_en": "r",
            "reason_kn": "r",
        },
        # Enum value outside options
        {
            "group_no": 1,
            "attribute_code": "category",
            "operator": "eq",
            "value": "INVALID_CAT",
            "reason_en": "r",
            "reason_kn": "r",
        },
        # Unknown attribute
        {
            "group_no": 1,
            "attribute_code": "no_such_attr",
            "operator": "eq",
            "value": 1,
            "reason_en": "r",
            "reason_kn": "r",
        },
    ],
)
def test_admin_rule_validation_rejects_invalid_rules(admin_client, bad_rule):
    token = _login(admin_client)
    headers = {"Authorization": f"Bearer {token}"}
    scheme_id = admin_client.get("/admin/schemes", headers=headers).json()[0]["id"]

    res = admin_client.post(
        f"/admin/schemes/{scheme_id}/rules", headers=headers, json=bad_rule
    )
    assert res.status_code == 422


def test_reminders_api_lifecycle(admin_client):
    token = _login(admin_client)
    scheme_id = admin_client.get(
        "/admin/schemes", headers={"Authorization": f"Bearer {token}"}
    ).json()[0]["id"]

    # Valid reminder -> 201
    res_ok = admin_client.post(
        "/reminders",
        json={"email": "Citizen@Example.org", "scheme_id": scheme_id},
    )
    assert res_ok.status_code == 201
    assert res_ok.json()["email"] == "citizen@example.org"
    assert res_ok.json()["sent"] is False

    # Duplicate active reminder -> 409
    res_dup = admin_client.post(
        "/reminders",
        json={"email": "citizen@example.org", "scheme_id": scheme_id},
    )
    assert res_dup.status_code == 409

    # Unknown scheme -> 404
    res_404 = admin_client.post(
        "/reminders",
        json={"email": "other@example.org", "scheme_id": 999999},
    )
    assert res_404.status_code == 404

    # Invalid email -> 422
    res_422 = admin_client.post(
        "/reminders",
        json={"email": "not-an-email", "scheme_id": scheme_id},
    )
    assert res_422.status_code == 422
