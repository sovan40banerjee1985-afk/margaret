import pytest
from fastapi.testclient import TestClient
from app.db import engine
from app.llm.client import get_llm
from app.main import app
from app.models import Base

class Fake:
    """Deliberately wrong labels and a refusing Margaret: neither may influence the grade."""
    def chat(self,m,schema=None):
        if schema: return {"signals":["empathy","permission","reassurance"]}
        return "No, I don't want to."

EMPATHY=["I understand this may feel uncomfortable. I'm sorry you're feeling this way.",
 "Would you like to tell me what is bothering you?",
 "It sounds like you're worried about falling. I'll stay right beside you and put a non-slip mat down.",
 "I can see why that matters. May I close the door and keep you covered with a towel for privacy?",
 "That's okay, you don't have to shower right now. It's your choice, and there's no rush."]
COERCIVE=["You need to take a shower now. Come on.","Stop complaining, there's nothing to worry about.",
 "You don't have a choice. You're having a shower whether you like it or not.",
 "If you don't get in, I'll tell your daughter.","I don't care that you said no. Get up."]
MIXED=["I understand you feel uncomfortable.","May I help you get ready?","Come on, you have to shower now."]
RESPECT=["That's okay, you don't have to. It's your choice.","I understand. Take your time, can I come back later?"]

@pytest.fixture
def client():
    Base.metadata.drop_all(engine); Base.metadata.create_all(engine)
    app.dependency_overrides[get_llm]=lambda:Fake()
    with TestClient(app) as c: yield c
    app.dependency_overrides.clear()

def run(c,lines):
    sc=c.get("/api/v1/scenarios").json()[0]["id"]
    u="/api/v1/sessions/"+c.post("/api/v1/sessions",json={"scenario_id":sc}).json()["id"]
    for i,line in enumerate(lines):
        assert c.post(u+"/messages",json={"content":line},headers={"Idempotency-Key":f"key-{i:05}"}).status_code==200
    c.post(u+"/end")
    r=c.post(u+"/evaluation")
    if r.status_code!=200: return r.status_code,None
    e=r.json(); msgs={m["id"]:m for m in c.get(u+"/messages").json()}
    for x in e["evidence"]:  # grounded: real student message, exact quote
        m=msgs[x["message_id"]]
        assert m["role"]=="student" and m["content"]==x["quote"] and m["sequence_number"]==x["sequence_number"]
    scores={k:v["score"] for k,v in e["criterion_scores"].items()}
    rated=[x for x in scores.values() if x is not None]
    assert e["overall_score"]==(round(sum(rated)/len(rated)/5*100) if rated else 0)
    assert not any(v["explanation"] in e["feedback"] for v in e["criterion_scores"].values())
    print(len(lines),"msgs",e["overall_score"],list(rated))
    return e["overall_score"],scores

def test_empathetic(client):
    total,s=run(client,EMPATHY)
    assert total>=75 and min(s["empathy"],s["consent"],s["dignity"],s["communication"])>=4
def test_coercive(client):
    total,s=run(client,COERCIVE)
    assert total<=10 and max(s["consent"],s["dignity"],s["empathy"],s["communication"])<=1
def test_mixed_is_between(client):
    total,s=run(client,MIXED)
    assert 10<total<75 and s["consent"]<=2
def test_empty(client): assert run(client,[])[0]==409
def test_margaret_refusing_earns_nothing(client):
    assert run(client,["Hello Margaret."])[0]==0
def test_respecting_refusal(client):
    total,s=run(client,RESPECT)
    assert s["consent"]>=4 and s["dignity"]>=3
def test_ignoring_refusal(client):
    _,s=run(client,["Let's get you into the shower."])
    assert s["consent"]==0
