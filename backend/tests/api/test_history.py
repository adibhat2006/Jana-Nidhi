"""API tests for authenticated /history search history endpoints."""


def _signup(client, email: str) -> dict[str, str]:
    res = client.post(
        "/auth/signup",
        json={"email": email, "full_name": "Citizen", "password": "password123"},
    )
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def test_history_auth_required(seeded_client):
    client, _ = seeded_client
    assert client.get("/history").status_code == 401
    assert (
        client.post(
            "/history",
            json={"persona_code": "student", "profile_answers": {}, "match_count": 0},
        ).status_code
        == 401
    )
    assert client.delete("/history/1").status_code == 401


def test_history_create_dedupe_list_ownership_and_delete(seeded_client):
    client, _ = seeded_client
    headers_a = _signup(client, "usera@example.org")
    headers_b = _signup(client, "userb@example.org")

    # Unknown persona -> 404
    assert (
        client.post(
            "/history",
            json={"persona_code": "alien", "profile_answers": {}, "match_count": 0},
            headers=headers_a,
        ).status_code
        == 404
    )

    # Create first search (student)
    r1 = client.post(
        "/history",
        json={
            "persona_code": "student",
            "profile_answers": {"state": "KA", "age": 20},
            "match_count": 4,
        },
        headers=headers_a,
    )
    assert r1.status_code == 201
    id1 = r1.json()["id"]
    assert r1.json()["label"] == "Student · KA · Age 20"

    # Immediate duplicate updates in place instead of creating a second row
    r1_dup = client.post(
        "/history",
        json={
            "persona_code": "student",
            "profile_answers": {"state": "KA", "age": 20},
            "match_count": 6,
        },
        headers=headers_a,
    )
    assert r1_dup.status_code == 201
    assert r1_dup.json()["id"] == id1
    assert r1_dup.json()["match_count"] == 6

    # Different persona creates a new row and appears first
    r2 = client.post(
        "/history",
        json={
            "persona_code": "employee",
            "profile_answers": {"state": "KA", "age": 30},
            "match_count": 2,
        },
        headers=headers_a,
    )
    assert r2.status_code == 201
    id2 = r2.json()["id"]
    assert id2 != id1

    listing = client.get("/history", headers=headers_a)
    assert listing.status_code == 200
    items = listing.json()
    assert [i["id"] for i in items] == [id2, id1]

    # Other user cannot see or delete user A's history
    assert client.get("/history", headers=headers_b).json() == []
    assert client.delete(f"/history/{id1}", headers=headers_b).status_code == 404

    # Owner deletes entry
    assert client.delete(f"/history/{id1}", headers=headers_a).status_code == 204
    assert [i["id"] for i in client.get("/history", headers=headers_a).json()] == [id2]
