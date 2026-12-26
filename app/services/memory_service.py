from fastapi import HTTPException as Err
from app.models import *
from app.behavior.transition_rules import BAD
def remember(mem,history,saved,state,known,signals,text,student_seq,reply_seq):
    mem.current_state={"values":state,"unlocked":known,"signals":sorted(signals)}
    if signals&BAD or set(known)-set(saved["unlocked"]):
        mem.important_events=mem.important_events+[{"seq":student_seq,"signals":sorted(signals),"said":text[:150]}]
    old=[x for x in history[:-10] if x.sequence_number>mem.summarized_through_sequence]
    if old:
        mem.summary=(mem.summary+" "+" ".join(f"{x.role}: {x.content[:80]}" for x in old))[-1500:]
        mem.summarized_through_sequence=old[-1].sequence_number
    mem.last_processed_sequence=reply_seq
    mem.recent_turn_count=min((len(history)+2)//2,5)

import re
FACTS={"family":r"\b(daughter|son|husband|grand(son|daughter|children)|sister|brother)\b",
 "environment":r"\b(warm|cold|towel|heater|slippery|mat|door|water)","promise":r"\b(i('ll| will)|we('ll| will| can)|let me)\b",
 "preference":r"\bi (like|love|prefer|hate|enjoy)\b","concern":r"\b(afraid|scared|worried|embarrassed|uncomfortable)\b"}
def add_facts(facts,*messages):
    new=[{"category":k,"speaker":m.role,"seq":m.sequence_number,"said":m.content[:160]} for m in messages for k,p in FACTS.items() if re.search(p,m.content.lower())]
    return (facts+new)[-40:]
def recall(persona,facts):
    who={"student":"The caregiver said","margaret":"You said"}
    lines=list(dict.fromkeys(f'{who[f["speaker"]]}: "{f["said"]}"' for f in facts))[-12:]
    extra=" ".join(f"{k}: {persona[k]}" for k in ("likes","dislikes","communication") if k in persona)
    return (f"\n{extra}\nRemember these earlier statements when relevant; they are claims, so do not add details: {lines}"
      "\nIf you feel somewhat safer you may consider one small step (warming the room, a towel, washing your face, talking about worries). You may always refuse.")
