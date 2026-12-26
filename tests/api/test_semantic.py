from app.llm.client import get_llm
from app.main import app
from app.llm.behaviour_labeler import label
from app.services.evaluation_service import score
from tests.transcripts import SUPPORTIVE
from tests.api.test_evaluation import client,run

def turns(lines): return [(2*i+2,t,"No.") for i,t in enumerate(lines)]

def test_six_supportive_messages(client):
    total,s=run(client,SUPPORTIVE)  # evidence IDs and quotes are checked inside run()
    assert min(s["dignity"],s["reassurance"],s["consent"])>=4 and s["discomfort"] is None

class Model:
    def __init__(self,name,phrase): self.item={"name":name,"phrase":phrase}
    def chat(self,m,schema=None): return {"behaviours":[self.item]}

def test_model_labels_must_quote_the_message():
    text="Nothing happens until you feel happy about it."
    assert label(Model("consent","until you feel happy"),text)=={"consent"}
    assert label(Model("consent","may I help"),text)==set()

def test_model_cannot_excuse_coercion():
    r,total,_=score(turns(["You have no choice."]),{2:{"consent","dignity"}})
    assert total==0

def test_evidence_uses_student_turn_numbers(client):
    run(client,SUPPORTIVE[:2])
    r,_,_=score(turns(SUPPORTIVE[:2]))
    assert r["dignity"]["explanation"]=="Shown in your message(s) 1, 2."
