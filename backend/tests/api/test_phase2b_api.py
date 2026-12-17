"""API tests for Phase 2B multilingual support and English fallback."""


def test_supported_language_hi_falls_back_to_english(seeded_client):
    client, _ = seeded_client

    personas_res = client.get("/personas?lang=hi")
    assert personas_res.status_code == 200
    assert personas_res.json()[0]["name"] == "Student"

    questions_res = client.get("/personas/student/questions?lang=hi")
    assert questions_res.status_code == 200
    assert questions_res.json()[0]["question"] == questions_res.json()[0]["question_en"]

    match_res = client.post(
        "/match",
        json={"persona": "student", "lang": "hi", "answers": {"state": "KA"}},
    )
    assert match_res.status_code == 200
    scheme_id = match_res.json()["eligible"][0]["id"]

    detail_res = client.get(f"/schemes/{scheme_id}?lang=hi")
    assert detail_res.status_code == 200
    assert detail_res.json()["name"] == detail_res.json()["name_en"]


def test_unsupported_language_returns_422(seeded_client):
    client, _ = seeded_client
    assert client.get("/personas?lang=xx").status_code == 422
    assert client.get("/personas/student/questions?lang=xx").status_code == 422
    assert client.get("/schemes/1?lang=xx").status_code == 422
    assert (
        client.post(
            "/match", json={"persona": "student", "lang": "xx", "answers": {}}
        ).status_code
        == 422
    )
