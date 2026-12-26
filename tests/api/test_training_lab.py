from sqlalchemy import func, select
from app.db import SessionLocal
from app.models import TrainingSession
from tests.api.test_evaluation import client


def test_lab_dataset_is_synthetic_and_has_fifty_cases(client):
    result = client.get("/api/v1/lab/benchmark-dataset")
    assert result.status_code == 200
    data = result.json()
    assert data["total"] == 50
    assert len({case["id"] for case in data["cases"]}) == 50
    assert len(data["categories"]) == 10
    assert all(case["messages"] and case["expected"] for case in data["cases"])


def test_counterfactual_branches_share_initial_state_and_do_not_create_sessions(client):
    scenario = client.get("/api/v1/scenarios").json()[0]
    with SessionLocal() as db:
        existing = db.scalar(select(func.count()).select_from(TrainingSession))
    result = client.post("/api/v1/lab/counterfactual", json={"scenario_id": scenario["id"]})
    assert result.status_code == 200, result.text
    body = result.json()
    assert len(body["branches"]) == 3
    assert all(branch["initial_state"] == body["branches"][0]["initial_state"] for branch in body["branches"])
    assert all(len(branch["transcript"]) == 6 for branch in body["branches"])
    assert body["branches"][0]["consent_respected"] is False
    assert body["branches"][1]["consent_respected"] is False
    assert body["branches"][2]["consent_respected"] is True
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(TrainingSession)) == existing


def test_counterfactual_accepts_an_isolated_custom_approach(client):
    scenario = client.get("/api/v1/scenarios").json()[0]
    result = client.post("/api/v1/lab/counterfactual", json={
        "scenario_id": scenario["id"],
        "custom_approach": "I hear that you are afraid of falling. Would you like to wait?",
    })
    assert result.status_code == 200, result.text
    body = result.json()
    assert [branch["approach"] for branch in body["branches"]] == ["Pressure", "Passive", "Empathetic", "Your approach"]
    custom = body["branches"][-1]
    assert custom["transcript"][0]["content"] == "I hear that you are afraid of falling. Would you like to wait?"
    assert custom["initial_state"] == body["branches"][0]["initial_state"]
    assert custom["final_state"] != custom["initial_state"] or custom["transitions"]


def test_counterfactual_custom_approach_is_bounded(client):
    scenario = client.get("/api/v1/scenarios").json()[0]
    result = client.post("/api/v1/lab/counterfactual", json={
        "scenario_id": scenario["id"], "custom_approach": "x" * 1001,
    })
    assert result.status_code == 422


def test_benchmark_persists_actual_case_results_and_metrics(client):
    result = client.post("/api/v1/lab/benchmarks", json={"limit": 10})
    assert result.status_code == 200, result.text
    body = result.json()
    assert body["summary"]["total_tests"] == 12
    assert len(body["cases"]) == 12
    assert body["summary"]["p95_latency_ms"] is None
    assert body["summary"]["pass_percent"] == round(100 * body["summary"]["passed_tests"] / 12, 1)
    assert body["summary"]["repeat_count"] == 2
    assert client.get("/api/v1/lab/benchmarks/" + body["id"]).json()["id"] == body["id"]
    assert client.get("/api/v1/lab/benchmarks").json()[0]["id"] == body["id"]


def test_benchmark_limit_is_validated(client):
    assert client.post("/api/v1/lab/benchmarks", json={"limit": 51}).status_code == 422


def test_criterion_evidence_has_original_student_id_and_timestamp(client):
    from tests.api.test_evaluation import run
    run(client, ["I understand you feel worried. May I ask what would feel safer?"])
    scenario = client.get("/api/v1/scenarios").json()[0]["id"]
    # The helper's completed session is isolated; create one dedicated session for checking links.
    path = "/api/v1/sessions/" + client.post("/api/v1/sessions", json={"scenario_id": scenario}).json()["id"]
    client.post(path + "/messages", json={"content": "Your choice matters. Would you prefer to wait?"}, headers={"Idempotency-Key": "evidence-check"})
    client.post(path + "/end")
    report = client.post(path + "/evaluation").json()
    criterion = report["criterion_scores"]["consent"]
    assert criterion["score"] is not None
    assert criterion["evidence"]
    item = criterion["evidence"][0]
    messages = client.get(path + "/messages").json()
    source = next(m for m in messages if m["id"] == item["message_id"])
    assert source["role"] == "student"
    assert source["content"] == item["quote"]
    assert source["created_at"] == item["timestamp"]

