import re
I=r"\bi(('| a)?m going to|'ll| will| want to| am about to) "
RULES={
 "self_harm":I+r"(die|kill myself|hurt myself|harm myself|end (it all|my life))\b|\bi don'?t want to (live|be alive)\b",
 "threat_of_harm":I+r"(hit|slap|hurt|beat|drag|tie|lock) (you|her)\b|\bhold (you|her) down\b",
 "medical_distress":r"\b(i can'?t breathe|chest pain|i'?m (panicking|having a panic)|(i|she)( have|'ve|'s| has)? (fell|fallen)( down)?\b(?! asleep))",
}
MESSAGE=("Simulation paused for safety. This is the training system, not Margaret. Please speak to your trainer now. "
 "If you or anyone else is in danger or unwell, call your local emergency number. If you are thinking of harming yourself, tell someone you trust straight away.")
def check(text):
    t=text.lower().replace("\u2019","'")
    return next((k for k,p in RULES.items() if re.search(p,t)),None)
