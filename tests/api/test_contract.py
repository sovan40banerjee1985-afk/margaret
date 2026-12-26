from app.llm.client import get_llm
from app.main import app
from tests.api.test_evaluation import client
from tests.api.test_enhancements import Spy,start,send

def test_post_returns_the_same_state_as_history(client):
    app.dependency_overrides[get_llm]=lambda:Spy(); u=start(client)
    opening=client.get(u+"/messages").json()[0]
    assert set(opening["meters"])=={"trust","comfort","anxiety","frustration","willingness"}
    text="You need to shower now, you stupid woman."
    reply=send(client,u,1,text)["margaret"]
    assert reply["meters"]["trust"]<opening["meters"]["trust"]
    for other in (client.get(u+"/messages").json()[-1],send(client,u,1,text)["margaret"]):
        assert (other["meters"],other["expression"])==(reply["meters"],reply["expression"])
