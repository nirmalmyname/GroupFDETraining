def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["llm_provider"] == "fake"


def test_list_and_get_breaks(client):
    breaks = client.get("/api/breaks").json()
    assert len(breaks) >= 5
    assert client.get(f"/api/breaks/{breaks[0]['break_id']}").status_code == 200
    assert client.get("/api/breaks/NOPE").status_code == 404


def test_triage_then_approve_flow(client):
    run = client.post("/api/breaks/BRK-0001/triage").json()
    assert run["status"] == "awaiting_approval"
    assert run["triage"]["break_type"] == "ssi_mismatch"
    assert run["proposal"]["draft_message"]

    # Second triage while waiting for approval is a conflict
    assert client.post("/api/breaks/BRK-0001/triage").status_code == 409

    done = client.post(
        "/api/breaks/BRK-0001/decision", json={"action": "approve", "reviewer": "analyst1"}
    ).json()
    assert done["status"] == "resolved"
    assert client.get("/api/breaks/BRK-0001").json()["status"] == "resolved"


def test_decision_without_pending_proposal_is_conflict(client):
    resp = client.post(
        "/api/breaks/BRK-0002/decision", json={"action": "approve", "reviewer": "analyst1"}
    )
    assert resp.status_code == 409


def test_edit_requires_message(client):
    client.post("/api/breaks/BRK-0003/triage")
    resp = client.post(
        "/api/breaks/BRK-0003/decision", json={"action": "edit", "reviewer": "analyst1"}
    )
    assert resp.status_code == 422


def test_decision_requires_reviewer(client):
    client.post("/api/breaks/BRK-0003/triage")
    resp = client.post("/api/breaks/BRK-0003/decision", json={"action": "approve", "reviewer": ""})
    assert resp.status_code == 422
