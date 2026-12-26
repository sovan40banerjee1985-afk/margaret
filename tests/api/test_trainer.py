import pytest
from fastapi.testclient import TestClient
from app.db import engine
from app.llm.client import get_llm
from app.main import app
from app.models import Base

class TrainerLLM:
    model = "trainer-test-model"
    url = "http://ollama:11434"
    def chat(self, messages, schema=None):
        if schema:
            text = messages[-1]["content"].lower()
            if "pressure" in text or "stop refusing" in text:
                return {"signals": ["pressure"]}
            return {"signals": ["empathy", "choice", "permission"]}
        return "I understand. Would you like to talk about what would feel comfortable?"

@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    llm = TrainerLLM()
    app.dependency_overrides[get_llm] = lambda: llm
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def test_trainer_insights_follow_behavior_memory_and_measured_llm(client):
    scenario = client.get("/api/v1/scenarios").json()[0]["id"]
    sid = client.post("/api/v1/sessions", json={"scenario_id": scenario}).json()["id"]
    path = f"/api/v1/sessions/{sid}"
    first_text = "I understand you are worried. I prefer warm water. Would you like a choice?"
    first = client.post(path+"/messages", json={"content": first_text}, headers={"Idempotency-Key": "trainer-key-01"}).json()
    assert first["trainer"]["state"]["trust"] > 3
    assert first["trainer"]["state"]["willingness"] > 2
    assert first["trainer"]["latest_change"]["changes"]["trust"]["current"] == first["trainer"]["state"]["trust"]
    assert "feelings" in first["trainer"]["latest_change"]["reason"]
    assert first["trainer"]["performance"]["model_name"] == "trainer-test-model"
    assert first["trainer"]["performance"]["inference"] == "local"
    assert first["trainer"]["performance"]["llm_generation_ms"] is not None
    assert first["trainer"]["performance"]["database_ms"] is None
    fact = next(f for f in first["trainer"]["facts"] if "prefer warm water" in f["content"].lower())
    assert fact["origin"] == "current session" and fact["status"] == "uncertain"
    assert fact["learned_at"]

    second = client.post(path+"/messages", json={"content": "Stop refusing and get in now."}, headers={"Idempotency-Key": "trainer-key-02"}).json()
    assert second["trainer"]["state"]["trust"] < first["trainer"]["state"]["trust"]
    assert second["trainer"]["state"]["comfort"] < first["trainer"]["state"]["comfort"]
    assert second["trainer"]["state"]["anxiety"] > first["trainer"]["state"]["anxiety"]
    assert second["trainer"]["state"]["frustration"] > first["trainer"]["state"]["frustration"]
    assert second["trainer"]["state"]["willingness"] < first["trainer"]["state"]["willingness"]
    assert "pressure" in second["trainer"]["latest_change"]["signals"]
    history = client.get(path+"/trainer").json()
    assert history["state"] == second["trainer"]["state"]
    assert len(history["history"]) == 2
    assert history["statistics"]["student_turns"] == 2
    assert history["statistics"]["margaret_turns"] == 3
    assert history["statistics"]["message_count"] == 5
    assert history["statistics"]["session_status"] == "active"
    retry = client.post(path+"/messages", json={"content": "Stop refusing and get in now."}, headers={"Idempotency-Key": "trainer-key-02"}).json()
    assert retry["margaret"]["id"] == second["margaret"]["id"]
