"""Compare rules alone with rules + your Ollama model: python -m tests.live_eval"""
from app.llm.client import get_llm
from app.llm.behaviour_labeler import label_all
from app.services.evaluation_service import score
from tests.transcripts import EMPATHETIC,COERCIVE,SUPPORTIVE
for name,lines in (("empathetic",EMPATHETIC),("coercive",COERCIVE),("supportive",SUPPORTIVE)):
    turns=[(i,t,"No.") for i,t in enumerate(lines,1)]
    semantic,used=label_all(get_llm(),turns)
    for mode,extra in (("rules",None),("rules+model",semantic if used else None)):
        if mode=="rules+model" and not used: print(name,"MODEL UNAVAILABLE"); continue
        r,total,_=score(turns,extra)
        print(name,mode,total,{k:v["score"] for k,v in r.items()})
    print(" model labels:",{n:sorted(v) for n,v in semantic.items()})
