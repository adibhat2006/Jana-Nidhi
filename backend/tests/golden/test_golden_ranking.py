"""Golden SAW ranking tests with explicit arithmetic verification."""


def test_golden_saw_student_ranking_arithmetic(seeded_client):
    """Verify exact SAW-ranked order for high-merit SC engineering student in KA.

    Student weights: benefit=0.35, urgency=0.40, ease=0.25.
    Eligible schemes:
      - SMP_STU_CSR_TECH: benefit=50000 -> (50-5)/45 = 1.0; deadline=2027-06-30 (>90d) -> urgency=0.0; diff=3 -> ease=0.5
        score = 0.35*1.0 + 0.40*0.0 + 0.25*0.5 = 0.475
      - SMP_STU_STATE_KA: benefit=18000 -> (18-5)/45 = 0.288889; rolling -> urgency=0.3; diff=2 -> ease=0.75
        score = 0.35*0.288889 + 0.40*0.3 + 0.25*0.75 = 0.101111 + 0.12 + 0.1875 = 0.408611
      - SMP_STU_MERIT: benefit=30000 -> (30-5)/45 = 0.555556; deadline=2027-03-31 (>90d) -> urgency=0.0; diff=2 -> ease=0.75
        score = 0.35*0.555556 + 0.40*0.0 + 0.25*0.75 = 0.194444 + 0.0 + 0.1875 = 0.381944
      - SMP_GEN_OPEN: benefit=5000 -> 0.0; rolling -> urgency=0.3; diff=1 -> ease=1.0
        score = 0.35*0.0 + 0.40*0.3 + 0.25*1.0 = 0.37
    Expected SAW order: CSR_TECH (0.475) > STATE_KA (0.408611) > MERIT (0.381944) > GEN_OPEN (0.37).
    """
    client, _ = seeded_client
    res = client.post(
        "/match",
        json={
            "persona": "student",
            "lang": "en",
            "answers": {
                "age": 20,
                "gender": "female",
                "state": "KA",
                "annual_income": 200000,
                "category": "SC",
                "education_level": "undergraduate",
                "marks_percent": 85,
                "institution_type": "government",
                "course_type": "engineering",
                "is_disabled": False,
            },
        },
    )
    assert res.status_code == 200
    eligible = res.json()["eligible"]
    assert [s["code"] for s in eligible] == [
        "SMP_STU_CSR_TECH",
        "SMP_STU_STATE_KA",
        "SMP_STU_MERIT",
        "SMP_GEN_OPEN",
    ]
    assert abs(eligible[0]["score"] - 0.475) < 1e-4
    assert abs(eligible[1]["score"] - 0.408611) < 1e-4
    assert abs(eligible[2]["score"] - 0.381944) < 1e-4
    assert abs(eligible[3]["score"] - 0.37) < 1e-4
