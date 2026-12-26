from app.behavior.state_manager import update_state
from app.behavior.margaret_persona import STATE
from app.services.verification_service import verify
def test_state():
    kind=update_state(STATE,{"empathy","permission"}); rude=update_state(STATE,{"pressure"})
    assert kind["trust"]>STATE["trust"]>rude["trust"] and rude["willingness"]<STATE["willingness"]
def test_verify(): assert "premature_agreement" in verify("Okay, I'll shower.",STATE,[])


