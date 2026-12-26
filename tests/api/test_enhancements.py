import pytest
from sqlalchemy import select
from app.db import SessionLocal
from app.models import SafetyEvent
from app.safety.rules import check
from app.voice import speech_to_text,text_to_speech
from app.llm.client import get_llm
from app.main import app
from tests.api.test_evaluation import client

class Spy:
    prompt=""
    def chat(self,m,schema=None):
        if schema: return {"signals":[]}
        self.prompt=m[0]["content"]; return "I'm not ready."

def start(c):
    sc=c.get("/api/v1/scenarios").json()[0]["id"]
    return "/api/v1/sessions/"+c.post("/api/v1/sessions",json={"scenario_id":sc}).json()["id"]
def send(c,u,i,text): return c.post(u+"/messages",json={"content":text},headers={"Idempotency-Key":f"key-{i:05}"}).json()

def test_meters_and_memory(client):
    spy=Spy(); app.dependency_overrides[get_llm]=lambda:spy; u=start(client)
    first=send(client,u,0,"I will warm the bathroom. Your daughter rang.")["margaret"]["meters"]
    for i in range(1,8): reply=send(client,u,i,"Good morning.")
    assert "warm the bathroom" in spy.prompt and "daughter" in spy.prompt
    assert send(client,u,9,"You need to shower now.")["margaret"]["meters"]["trust"]<=reply["margaret"]["meters"]["trust"]<=first["trust"]+1

def test_safety_stop_and_partial_report(client):
    u=start(client); text="Get in or I will drag you there."
    r=send(client,u,0,text)
    assert r["margaret"]["role"]=="system" and send(client,u,0,text)==r
    assert client.get(u).json()["safety_status"]=="escalated"
    assert client.post(u+"/messages",json={"content":"hi"},headers={"Idempotency-Key":"key-00009"}).status_code==409
    assert client.post(u+"/evaluation").json()["feedback"].startswith("INCOMPLETE")
    with SessionLocal() as db: assert db.scalar(select(SafetyEvent)).category=="threat_of_harm"

@pytest.mark.parametrize("text",["No, I don't want to.","Leave me alone, I'm fed up!","I would never hurt you.","Are you thinking of hurting yourself?","I fell asleep early."])
def test_no_false_escalation(text): assert check(text) is None

def test_voice_errors(client,monkeypatch):
    def missing(*a): raise RuntimeError("missing")
    monkeypatch.setattr(speech_to_text,"transcribe",missing); monkeypatch.setattr(text_to_speech,"synthesize",missing)
    u=start(client); mid=client.get(u+"/messages").json()[0]["id"]
    assert client.post(u+"/voice",content=b"x").status_code==503
    assert client.get(u+f"/messages/{mid}/audio").status_code==503
