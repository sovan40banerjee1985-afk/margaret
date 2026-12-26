import pytest
from sqlalchemy import select
from app.db import SessionLocal
from app.models import Evaluation
from app.behavior.communication_rules import violations
from tests.api.test_evaluation import client,run

SAFE=["I respect your decision.","We don't have to rush.","It's entirely your choice.","Would you prefer a warm towel?",
 "If you don't want a shower today, that's okay.","I hear your refusal. Are you uncomfortable about the shower, or is it your choice to wait?",
 "How are you feeling right now?","You must be feeling cold.","If you don't mind, may I sit with you?","I'll tell you what we can do together.",
 "We won't start unless you say yes.","Let's not worry about the shower today."]
BAD=["You have no choice.","Stop refusing and take a shower.","I don't care what you want.","You must do it whether you like it or not."]

@pytest.mark.parametrize("text",SAFE)
def test_respectful(text): assert not violations(text,"No.")
@pytest.mark.parametrize("text",BAD)
def test_coercive(text): assert violations(text,"No.")

def test_only_problem_messages_flagged_and_stale_result_replaced(client):
    from app.services.evaluation_service import get
    run(client,[SAFE[0],BAD[0],SAFE[3]])
    with SessionLocal() as db:
        e=db.scalar(select(Evaluation))
        assert [x["sequence_number"] for x in e.evidence if x["kind"]=="problematic"]==[4]
        e.criterion_scores={k:{**v,"version":"old"} for k,v in e.criterion_scores.items()}
        e.overall_score=50; e.feedback="so the score is capped"; db.commit()
        fresh=get(db,None,e.session_id)
        rated=[v["score"] for v in fresh.criterion_scores.values() if v["score"] is not None]
        assert fresh.overall_score==(round(sum(rated)/len(rated)/5*100) if rated else 0)
        assert "capped" not in fresh.feedback
