def expression(state):
    if not state: return "uneasy"
    if state["frustration"]>=55: return "angry"
    if state["anxiety"]>=60: return "anxious"
    if state["willingness"]>=60: return "relieved"
    if state["comfort"]>=45: return "calm"
    return "uneasy"
