from app.behavior.transition_rules import BAD,EFFECTS
def clamp(v): return max(0,min(100,v))
def update_state(state,signals,previous=()):
    d=[0,0,0,0]
    for s in set(signals)&EFFECTS.keys():
        scale=0.5 if s not in BAD and s in previous else 1
        d=[a+b*scale for a,b in zip(d,EFFECTS[s])]
    new={k:clamp(state[k]+round(max(-15,min(15,x)))) for k,x in zip(["trust","comfort","anxiety","frustration"],d)}
    target=(new["trust"]+new["comfort"]+200-new["anxiety"]-new["frustration"])//4
    if new["trust"]<40: target=min(target,35)
    w=state["willingness"]
    step=max(-15,min(12,target-w))
    if BAD&set(signals): step=min(step,-8)
    new["willingness"]=clamp(w+step)
    return new
