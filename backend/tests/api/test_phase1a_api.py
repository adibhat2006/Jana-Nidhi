"""API tests for /personas, /personas/{code}/questions, /match, and seed idempotency."""

from app.models import Attribute, EligibilityRule, Persona, Scheme
from app.seed import seed_all


def test_seed_is_idempotent(seeded_client):
    _, session_factory = seeded_client
    with session_factory() as db:
        before = (
            db.query(Persona).count(),
            db.query(Attribute).count(),
            db.query(Scheme).count(),
            db.query(EligibilityRule).count(),
        )
        seed_all(db)
        after = (
            db.query(Persona).count(),
            db.query(Attribute).count(),
            db.query(Scheme).count(),
            db.query(EligibilityRule).count(),
        )
    assert before == after == (5, 24, 14, 34)


def test_get_personas_en_and_kn(seeded_client):
    client, _ = seeded_client
    res_en = client.get("/personas?lang=en")
    assert res_en.status_code == 200
    data_en = res_en.json()
    assert len(data_en) == 5
    assert [p["code"] for p in data_en] == [
        "student",
        "employee",
        "senior_citizen",
        "farmer_entrepreneur",
        "general",
    ]
    assert data_en[0]["name"] == "Student"

    res_kn = client.get("/personas?lang=kn")
    assert res_kn.status_code == 200
    assert res_kn.json()[0]["name"] == "ವಿದ್ಯಾರ್ಥಿ"


def test_get_persona_questions_ordered_and_404(seeded_client):
    client, _ = seeded_client
    res = client.get("/personas/student/questions?lang=kn")
    assert res.status_code == 200
    questions = res.json()
    assert len(questions) == 10
    orders = [q["display_order"] for q in questions]
    assert orders == sorted(orders)
    assert questions[0]["code"] == "age"
    assert questions[0]["is_core"] is True
    assert questions[0]["question"] == questions[0]["question_kn"]

    res_404 = client.get("/personas/unknown_persona/questions")
    assert res_404.status_code == 404


def test_match_validation_errors(seeded_client):
    client, _ = seeded_client

    # Unknown persona -> 404
    res_404 = client.post(
        "/match", json={"persona": "alien", "lang": "en", "answers": {}}
    )
    assert res_404.status_code == 404

    # Invalid enum value -> 422
    res_enum = client.post(
        "/match",
        json={"persona": "student", "lang": "en", "answers": {"category": "INVALID"}},
    )
    assert res_enum.status_code == 422

    # Wrong type for number (string) -> 422
    res_num_str = client.post(
        "/match",
        json={"persona": "student", "lang": "en", "answers": {"age": "twenty"}},
    )
    assert res_num_str.status_code == 422

    # Wrong type for number (boolean) -> 422
    res_num_bool = client.post(
        "/match",
        json={"persona": "student", "lang": "en", "answers": {"age": True}},
    )
    assert res_num_bool.status_code == 422

    # Wrong type for boolean -> 422
    res_bool = client.post(
        "/match",
        json={"persona": "student", "lang": "en", "answers": {"is_disabled": "yes"}},
    )
    assert res_bool.status_code == 422

    # Unknown attribute -> 422
    res_attr = client.post(
        "/match",
        json={"persona": "student", "lang": "en", "answers": {"nonexistent": 1}},
    )
    assert res_attr.status_code == 422


def test_match_partial_profile_returns_need_info_not_not_eligible(seeded_client):
    client, _ = seeded_client
    res = client.post(
        "/match",
        json={
            "persona": "student",
            "lang": "en",
            "answers": {"state": "KA", "annual_income": 150000, "marks_percent": None},
        },
    )
    assert res.status_code == 200
    body = res.json()
    eligible_codes = [s["code"] for s in body["eligible"]]
    need_info_codes = [s["code"] for s in body["need_info"]]

    assert "SMP_GEN_OPEN" in eligible_codes
    assert "SMP_STU_MERIT" in need_info_codes
    assert body["not_eligible_count"] == 0
