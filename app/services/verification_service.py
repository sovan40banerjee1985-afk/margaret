import re
from app.models import ResponseVerification
def verify(reply,state,locked_words):
    r=reply.lower(); fails=[]
    if not 2<=len(reply.strip())<=600: fails.append("length")
    if re.search(r"\b(as an ai|language model|assistant)\b|^\s*[\[{]|system prompt",r): fails.append("persona")
    if any(w in r for w in locked_words): fails.append("revealed_hidden_concern")
    if state["willingness"]<60 and re.search(r"\b(okay|ok|alright|yes|fine)\b.{0,30}\b(shower|wash)|let'?s (go|do it)|i'?ll (have a )?(shower|wash)",r):
        fails.append("premature_agreement")
    return fails
def record(db,message_id,retries,rejected):
    db.add(ResponseVerification(message_id=message_id,status="fallback" if "fallback_used" in rejected else "regenerated" if rejected else "passed",checks=rejected,
        failure_reason=", ".join(sorted(set(rejected))) or None,regeneration_attempts=retries))
