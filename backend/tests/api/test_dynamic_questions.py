"""API tests for GET /questions dynamic field discovery and seed_real_schemes."""

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.db import Base
from app.models import Scheme
from app.seed_real_schemes import REAL_SCHEMES, seed_real_schemes


def test_get_questions_for_persona_and_all_schemes(seeded_client):
    client, _ = seeded_client

    # Student sample schemes require: age, state, annual_income, category, education_level, marks_percent, institution_type, course_type, is_disabled
    res = client.get("/questions?persona=student&lang=en")
    assert res.status_code == 200
    items = res.json()
    fields = [item["field"] for item in items]

    # Must include all fields referenced in active student scheme rules + state prefilter
    for expected in (
        "age",
        "state",
        "annual_income",
        "category",
        "education_level",
        "marks_percent",
        "institution_type",
        "course_type",
        "is_disabled",
    ):
        assert expected in fields

    # Must NOT include fields from unrelated personas (e.g. land_acres, monthly_wage)
    assert "land_acres" not in fields
    assert "monthly_wage" not in fields

    # Verify schema fields
    cat = next(i for i in items if i["field"] == "category")
    assert cat["input_type"] == "select"
    assert isinstance(cat["options"], list) and "SC" in cat["options"]
    assert cat["i18n_key"] == "questions.category"

    # Without persona -> deduplicated across all active schemes
    all_res = client.get("/questions")
    assert all_res.status_code == 200
    all_fields = [i["field"] for i in all_res.json()]
    assert len(all_fields) == len(set(all_fields))
    assert "land_acres" in all_fields

    # Unknown persona -> 404
    assert client.get("/questions?persona=unknown").status_code == 404


def test_seed_real_schemes_is_idempotent_and_replaces_samples(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'real_seed.db'}")
    Session = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    with Session() as db:
        loaded1 = seed_real_schemes(db)
        loaded2 = seed_real_schemes(db)
        assert loaded1 == loaded2 == len(REAL_SCHEMES)

        schemes = db.scalars(select(Scheme)).all()
        assert len(schemes) == len(REAL_SCHEMES)
        assert all(s.is_sample is False for s in schemes)
        assert all(
            bool(s.source_url) and s.verification_status == "unverified"
            for s in schemes
        )

    engine.dispose()
