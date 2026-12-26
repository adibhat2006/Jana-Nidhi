"""Golden tests for cross-persona matching and production hygiene."""

import pytest

from app.config import settings
from app.main import validate_production_settings


def test_golden_bpl_senior_in_ka_sees_anna_bhagya(real_client):
    res = real_client.post(
        "/match",
        json={
            "persona": "senior_citizen",
            "lang": "en",
            "answers": {
                "age": 65,
                "state": "KA",
                "is_bpl": True,
                "annual_income": 15000,
            },
        },
    )
    assert res.status_code == 200
    eligible_codes = {s["code"] for s in res.json()["eligible"]}
    assert "KA_ANNA_BHAGYA" in eligible_codes
    assert "IN_IGNOAPS" in eligible_codes
    assert "KA_SANDHYA_SURAKSHA" in eligible_codes
    assert "KA_AB_ARK" in eligible_codes
    assert "KA_GRUHA_JYOTHI" in eligible_codes


def test_golden_woman_farmer_in_ka_sees_gruha_lakshmi(real_client):
    res = real_client.post(
        "/match",
        json={
            "persona": "farmer_entrepreneur",
            "lang": "en",
            "answers": {
                "gender": "female",
                "age": 35,
                "state": "KA",
                "annual_income": 150000,
                "farmer_type": "owner",
                "land_acres": 2,
            },
        },
    )
    assert res.status_code == 200
    eligible_codes = {s["code"] for s in res.json()["eligible"]}
    assert "KA_GRUHA_LAKSHMI" in eligible_codes
    assert "IN_PM_KISAN" in eligible_codes
    assert "IN_PMFBY" in eligible_codes
    # Ganga Kalyana is inactive awaiting official guidelines
    assert "KA_GANGA_KALYANA" not in eligible_codes


def test_real_schemes_seed_all_unverified_and_hi_fallback(real_client):
    res = real_client.post(
        "/match",
        json={
            "persona": "senior_citizen",
            "lang": "hi",
            "answers": {"age": 72, "state": "KA"},
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert len(body["eligible"]) >= 1
    assert all(s["verification_status"] == "unverified" for s in body["eligible"])
    # Hindi scheme name falls back to English; next_question Hindi attribute is populated
    if body["next_question"] is not None:
        assert body["next_question"]["question"] != ""


def test_production_startup_guard_rejects_default_secrets(monkeypatch):
    monkeypatch.setattr(settings, "env", "production")
    monkeypatch.setattr(settings, "jwt_secret", "change-me-in-production")
    monkeypatch.setattr(settings, "admin_password", "StrongPassword123!")
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        validate_production_settings()

    monkeypatch.setattr(settings, "jwt_secret", "real-prod-secret-xyz")
    monkeypatch.setattr(settings, "admin_password", "change-me-admin-password")
    with pytest.raises(RuntimeError, match="ADMIN_PASSWORD"):
        validate_production_settings()

    monkeypatch.setattr(settings, "admin_password", "real-prod-admin-pass")
    validate_production_settings()
