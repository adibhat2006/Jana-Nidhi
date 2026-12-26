"""API tests for Phase 2A: SAW in POST /match, next_question, and GET /schemes/{id}."""


def test_match_returns_saw_scores_and_next_question_resolves_scheme(seeded_client):
    client, _ = seeded_client

    # Partial student profile: annual_income=200000, state=KA, age=20
    # Missing attributes across need_info: marks_percent, education_level, category, is_disabled, course_type, institution_type
    res1 = client.post(
        "/match",
        json={
            "persona": "student",
            "lang": "en",
            "answers": {"age": 20, "state": "KA", "annual_income": 200000},
        },
    )
    assert res1.status_code == 200
    body1 = res1.json()
    assert len(body1["eligible"]) == 1
    assert "score_breakdown" in body1["eligible"][0]
    assert 0.0 <= body1["eligible"][0]["score"] <= 1.0

    next_q = body1["next_question"]
    assert next_q is not None
    assert next_q["code"] in {
        "has_bank_account",
        "category",
        "education_level",
        "marks_percent",
        "institution_type",
        "course_type",
        "is_disabled",
    }

    # Answering category="SC" resolves SMP_STU_STATE_KA from need_info -> eligible!
    res2 = client.post(
        "/match",
        json={
            "persona": "student",
            "lang": "en",
            "answers": {
                "age": 20,
                "state": "KA",
                "annual_income": 200000,
                "category": "SC",
            },
        },
    )
    assert res2.status_code == 200
    body2 = res2.json()
    eligible_codes = {s["code"] for s in body2["eligible"]}
    assert "SMP_STU_STATE_KA" in eligible_codes
    assert len(body2["need_info"]) < len(body1["need_info"])


def test_get_scheme_detail_en_kn_and_404(seeded_client):
    client, _ = seeded_client

    # Get an existing scheme ID from /match
    match_res = client.post(
        "/match",
        json={"persona": "general", "lang": "en", "answers": {"state": "KA"}},
    )
    scheme_id = match_res.json()["eligible"][0]["id"]

    res_en = client.get(f"/schemes/{scheme_id}?lang=en")
    assert res_en.status_code == 200
    detail_en = res_en.json()
    assert detail_en["id"] == scheme_id
    assert detail_en["is_sample"] is True
    assert isinstance(detail_en["documents"], list)
    assert isinstance(detail_en["rules"], list)

    res_kn = client.get(f"/schemes/{scheme_id}?lang=kn")
    assert res_kn.status_code == 200
    detail_kn = res_kn.json()
    assert detail_kn["name"] == detail_kn["name_kn"]
    assert detail_kn["description"] == detail_kn["description_kn"]

    res_404 = client.get("/schemes/999999")
    assert res_404.status_code == 404
