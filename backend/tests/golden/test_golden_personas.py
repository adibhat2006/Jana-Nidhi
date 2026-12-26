"""Golden-persona tests against seeded sample data (updated for cross-persona matching)."""


def test_golden_01_high_merit_sc_engineering_student_ka(seeded_client):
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
    body = res.json()
    assert [s["code"] for s in body["eligible"]] == [
        "SMP_STU_CSR_TECH",
        "SMP_STU_STATE_KA",
        "SMP_STU_MERIT",
        "SMP_GEN_OPEN",
    ]


def test_golden_02_student_partial_profile_need_info(seeded_client):
    client, _ = seeded_client
    res = client.post(
        "/match",
        json={
            "persona": "student",
            "lang": "en",
            "answers": {"state": "KA", "annual_income": 150000},
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert [s["code"] for s in body["eligible"]] == ["SMP_GEN_OPEN"]
    need_codes = {s["code"] for s in body["need_info"]}
    assert {"SMP_STU_MERIT", "SMP_STU_STATE_KA", "SMP_STU_CSR_TECH"}.issubset(
        need_codes
    )
    assert body["not_eligible_count"] == 0


def test_golden_03_student_exact_income_and_marks_boundary(seeded_client):
    client, _ = seeded_client
    res = client.post(
        "/match",
        json={
            "persona": "student",
            "lang": "en",
            "answers": {
                "age": 18,
                "state": "KA",
                "annual_income": 250000,
                "category": "GEN",
                "education_level": "postgraduate",
                "marks_percent": 75,
                "institution_type": "private",
                "course_type": "general",
                "is_disabled": False,
            },
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert [s["code"] for s in body["eligible"]] == ["SMP_STU_MERIT", "SMP_GEN_OPEN"]
    assert body["not_eligible_count"] >= 2


def test_golden_04_unorganised_worker_ka_excludes_mh(seeded_client):
    client, _ = seeded_client
    res = client.post(
        "/match",
        json={
            "persona": "employee",
            "lang": "en",
            "answers": {
                "age": 35,
                "state": "KA",
                "annual_income": 216000,
                "occupation_sector": "unorganised",
                "employment_status": "employed",
                "monthly_wage": 18000,
                "has_bank_account": True,
            },
        },
    )
    assert res.status_code == 200
    body = res.json()
    eligible_codes = [s["code"] for s in body["eligible"]]
    assert eligible_codes == ["SMP_EMP_UNORG", "SMP_EMP_SKILL", "SMP_GEN_OPEN"]


def test_golden_05_organised_worker_mh_includes_mh_scheme(seeded_client):
    client, _ = seeded_client
    res = client.post(
        "/match",
        json={
            "persona": "employee",
            "lang": "en",
            "answers": {
                "age": 30,
                "state": "MH",
                "annual_income": 300000,
                "occupation_sector": "organised",
                "employment_status": "employed",
                "monthly_wage": 25000,
                "has_bank_account": True,
            },
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert [s["code"] for s in body["eligible"]] == [
        "SMP_GEN_MH_ONLY",
        "SMP_EMP_SKILL",
        "SMP_GEN_OPEN",
    ]
    assert body["not_eligible_count"] >= 1


def test_golden_06_senior_citizen_bpl_group1_pass(seeded_client):
    client, _ = seeded_client
    res = client.post(
        "/match",
        json={
            "persona": "senior_citizen",
            "lang": "en",
            "answers": {
                "age": 60,
                "state": "KA",
                "annual_income": 150000,
                "is_bpl": True,
                "is_widow": False,
                "has_bank_account": True,
            },
        },
    )
    assert res.status_code == 200
    body = res.json()
    eligible_codes = {s["code"] for s in body["eligible"]}
    assert {"SMP_SEN_PENSION", "SMP_GEN_OPEN"}.issubset(eligible_codes)


def test_golden_07_senior_widow_non_bpl_group2_or_branch(seeded_client):
    client, _ = seeded_client
    res = client.post(
        "/match",
        json={
            "persona": "senior_citizen",
            "lang": "en",
            "answers": {
                "age": 65,
                "state": "KA",
                "annual_income": 120000,
                "is_bpl": False,
                "is_widow": True,
                "has_bank_account": True,
            },
        },
    )
    assert res.status_code == 200
    body = res.json()
    eligible_codes = {s["code"] for s in body["eligible"]}
    assert {"SMP_SEN_PENSION", "SMP_SEN_WIDOW", "SMP_GEN_OPEN"}.issubset(eligible_codes)


def test_golden_08_farmer_entrepreneur_boundary_values(seeded_client):
    client, _ = seeded_client
    res = client.post(
        "/match",
        json={
            "persona": "farmer_entrepreneur",
            "lang": "en",
            "answers": {
                "age": 40,
                "state": "KA",
                "farmer_type": "owner",
                "land_acres": 5,
                "is_entrepreneur": True,
                "business_age_years": 3,
                "has_bank_account": True,
            },
        },
    )
    assert res.status_code == 200
    body = res.json()
    eligible_codes = {s["code"] for s in body["eligible"]}
    assert {"SMP_FRM_ENT", "SMP_FRM_INPUT", "SMP_GEN_OPEN"}.issubset(eligible_codes)


def test_golden_09_farmer_zero_acres_fails_gt_zero(seeded_client):
    client, _ = seeded_client
    res = client.post(
        "/match",
        json={
            "persona": "farmer_entrepreneur",
            "lang": "en",
            "answers": {
                "farmer_type": "labourer",
                "land_acres": 0,
                "is_entrepreneur": False,
                "business_age_years": 0,
                "has_bank_account": False,
            },
        },
    )
    assert res.status_code == 200
    body = res.json()
    eligible_codes = {s["code"] for s in body["eligible"]}
    assert "SMP_FRM_INPUT" not in eligible_codes
    assert "SMP_FRM_ENT" not in eligible_codes
    assert body["not_eligible_count"] >= 2


def test_golden_10_general_citizen_ka_excludes_inactive_and_mh(seeded_client):
    client, _ = seeded_client
    res = client.post(
        "/match",
        json={
            "persona": "general",
            "lang": "kn",
            "answers": {
                "age": 30,
                "state": "KA",
                "is_bpl": True,
                "family_size": 2,
            },
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert [s["code"] for s in body["eligible"]] == ["SMP_GEN_BPL", "SMP_GEN_OPEN"]
    assert body["eligible"][0]["name"] == "ಮಾದರಿ: ಬಿಪಿಎಲ್ ಕುಟುಂಬ ಉಪಯುಕ್ತತೆ ನೆರವು"
    assert "SMP_GEN_INACTIVE" not in {s["code"] for s in body["eligible"]}
    assert "SMP_GEN_MH_ONLY" not in {s["code"] for s in body["eligible"]}
