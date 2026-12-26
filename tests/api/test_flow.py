import os
os.environ.setdefault("DATABASE_URL","sqlite:////tmp/margaret_test.db")
from fastapi.testclient import TestClient
from app.db import engine
from app.llm.client import get_llm
from app.core.exceptions import LLMError
from app.main import app
from app.models import Base

class Fake:
    down=False
    def chat(self,m,schema=None):
        if self.down: raise LLMError("down")
        if not schema: return "I would rather not just now."
        if "signals" in schema["properties"]: return {"signals":[]}
        return {"score":5,"explanation":"ok","refs":[2,999]}

def test_flow():
    Base.metadata.drop_all(engine); Base.metadata.create_all(engine)
    fake=Fake(); app.dependency_overrides[get_llm]=lambda:fake
    with TestClient(app) as c:
        sc=c.get("/api/v1/scenarios").json()[0]
        assert "initial_persona" not in sc
        u="/api/v1/sessions/"+c.post("/api/v1/sessions",json={"scenario_id":sc["id"]}).json()["id"]
        send=lambda k,t:c.post(u+"/messages",json={"content":t},headers={"Idempotency-Key":k})
        fake.down=True
        assert send("key-00001","You have to shower right now").status_code==503
        fake.down=False
        a=send("key-00001","You have to shower right now"); assert a.status_code==200
        assert send("key-00001","You have to shower right now").json()==a.json()
        assert send("key-00001","different").status_code==422
        assert len(c.get(u+"/messages").json())==3
        assert c.post(u+"/evaluation").status_code==409
        c.post(u+"/end")
        e=c.post(u+"/evaluation").json()
        assert e["overall_score"]<=50 and [x["sequence_number"] for x in e["evidence"]]==[2]

