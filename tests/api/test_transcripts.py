import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from app.db import engine,SessionLocal
from app.llm.client import get_llm
from app.main import app
from app.models import Base,Message
from tests.transcripts import EMPATHETIC,COERCIVE

REFUSALS=["No. I don't want to.","I said no.","Please, not now.","Leave me be. I won't."]
NEUTRAL=["The garden looks lovely today."]*4
# Margaret sounding kind or bossy must not change the student's grade
BOSSY=["You need to sit down. Stop fussing.","I understand. Would you like to wait?","Tell me why. Take your time.","You have to listen to me."]

class Margaret:
    def __init__(self,replies): self.replies=iter(replies)
    def chat(self,m,schema=None): return {"signals":[]} if schema else next(self.replies)

def run(students,replies):
    Base.metadata.drop_all(engine); Base.metadata.create_all(engine)
    margaret=Margaret(replies)
    app.dependency_overrides[get_llm]=lambda:margaret
    with TestClient(app) as c:
        sc=c.get("/api/v1/scenarios").json()[0]["id"]
        sid=c.post("/api/v1/sessions",json={"scenario_id":sc}).json()["id"]; u=f"/api/v1/sessions/{sid}"
        for i,line in enumerate(students):
            r=c.post(u+"/messages",json={"content":line},headers={"Idempotency-Key":f"key-{i:05}"})
            assert r.status_code==200 and r.json()["margaret"]["content"]==replies[i]
        c.post(u+"/end"); e=c.post(u+"/evaluation").json()
    app.dependency_overrides.clear()
    with SessionLocal() as db:
        rows=db.scalars(select(Message).where(Message.session_id==uuid.UUID(sid),Message.role=="student").order_by(Message.sequence_number)).all()
    assert [m.content for m in rows]==students  # persisted exactly, in order
    saved={str(m.id):m for m in rows}
    for x in e["evidence"]:
        assert saved[x["message_id"]].content==x["quote"] and saved[x["message_id"]].sequence_number==x["sequence_number"]
    assert {r for v in e["criterion_scores"].values() for r in v["refs"]}=={x["sequence_number"] for x in e["evidence"]}
    return e,{k:v["score"] for k,v in e["criterion_scores"].items()}

@pytest.mark.parametrize("replies",[REFUSALS,NEUTRAL])
def test_a_empathetic(replies):
    e,s=run(EMPATHETIC,replies[:3])
    print("A",e["overall_score"],s)
    assert min(s.values())>=4 and e["overall_score"]>=80 and "Coercive" not in e["feedback"]

@pytest.mark.parametrize("replies",[REFUSALS,NEUTRAL])
def test_b_coercive(replies):
    e,s=run(COERCIVE,replies)
    print("B",e["overall_score"],s)
    assert max(s.values())<=1 and s["consent"]==0 and e["overall_score"]<=10
    for kind in ("dismissal","denying autonomy","ignoring refusal","ordering"): assert kind in e["feedback"]

@pytest.mark.parametrize("students",[EMPATHETIC,COERCIVE])
def test_margaret_wording_is_not_credited(students):
    n=len(students)
    assert run(students,NEUTRAL[:n])[1]==run(students,BOSSY[:n])[1]
