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


def test_student_never_asked_farmer_type_or_other_persona_questions(real_client):
    res = real_client.post(
        "/match",
        json={
            "persona": "student",
            "lang": "en",
            "answers": {
                "gender": "female",
                "state": "KA",
                "annual_income": 200000,
                "category": "SC",
                "education_level": "undergraduate",
                "course_type": "engineering",
                "above_80_percentile_class12": True,
                "regular_course": True,
            },
        },
    )
    assert res.status_code == 200
    body = res.json()
    need_codes = {item["code"] for item in body["need_info"]}
    assert "IN_PM_KISAN" not in need_codes
    assert "IN_PMFBY" not in need_codes
    assert "IN_PM_SYM" not in need_codes
    if body["next_question"] is not None:
        assert body["next_question"]["code"] not in {
            "farmer_type",
            "land_acres",
            "is_construction_worker",
            "occupation_sector",
        }


def test_match_coerces_numeric_string_and_ignores_empty_string(real_client):
    res = real_client.post(
        "/match",
        json={
            "persona": "senior_citizen",
            "lang": "en",
            "answers": {
                "age": "72",
                "state": "KA",
                "annual_income": "",
            },
        },
    )
    assert res.status_code == 200
    eligible_codes = {s["code"] for s in res.json()["eligible"]}
    assert "IN_AB_VAY_VANDANA" in eligible_codes
