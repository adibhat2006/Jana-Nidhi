"""Phase 7A tests for assistant persona relevance, need_info grouping, and tie-breaks."""


def test_senior_72_never_asked_education_or_farmer_before_persona_exhausted(
    real_client,
):
    res = real_client.post(
        "/match",
        json={
            "persona": "senior_citizen",
            "lang": "en",
            "answers": {"age": 72, "state": "KA"},
        },
    )
    assert res.status_code == 200
    next_q = res.json()["next_question"]
    assert next_q is not None
    # Persona attributes for senior_citizen: age, gender, state, annual_income, category, is_bpl, is_widow, is_disabled, has_bank_account
    assert next_q["code"] in {"annual_income", "is_bpl", "gender", "has_bank_account"}
    assert next_q["code"] not in {"education_level", "farmer_type"}


def test_student_tn_sees_at_most_2_cards_in_main_need_info_group(real_client):
    res = real_client.post(
        "/match",
        json={
            "persona": "student",
            "lang": "en",
            "answers": {"age": 20, "state": "TN", "has_bank_account": True},
        },
    )
    assert res.status_code == 200
    need_info = res.json()["need_info"]
    main_group = [
        item
        for item in need_info
        if "student" in item["personas"] or len(item["missing"]) == 1
    ]
    assert len(main_group) <= 2
