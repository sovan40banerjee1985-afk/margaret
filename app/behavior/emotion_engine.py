import re
from app.behavior.communication_rules import violations
def backstop(text): return {{"insult":"insult","dismissal":"dismissal"}.get(k,"pressure") for k in violations(text)}
def unlocked(concerns,state,signals,already):
    out=list(already)
    for c in concerns:
        if c["text"] not in out and state["trust"]>=c["trust"] and c["signal"] in signals: out.append(c["text"])
    return out
def describe(state): return {k:("low" if v<35 else "moderate" if v<65 else "high") for k,v in state.items()}
