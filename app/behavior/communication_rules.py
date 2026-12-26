"""Deterministic detection of caregiver behaviour. Only student text is ever credited or penalised."""
import re
def any_of(*patterns): return "|".join(patterns)
ACT=r"(take|have|get|shower|wash|bathe|do|come|go|stand|undress|listen|stop)\b"
VIOLATIONS={
 "ordering":any_of(r"\byou (need to|have to|must|'ve got to|have got to|got to|gotta) (just )?"+ACT,r"\b(come on|hurry up|do it now)\b",
   r"\b(shower|wash|bathe|get up|get in)\b[^.?!]{0,20}\bnow\b(?![^.!?]*\?)",
   r"(^|[.!?]\s*)(now,? |just )?(get (up|in|into|undressed)|take (a|your) (shower|bath)|go (and )?(shower|wash)|stand up)\b"),
 "dismissal":any_of(r"\bstop (complaining|fussing|whining|being|refusing|arguing)\b",r"\bdon'?t be (silly|difficult|a baby)\b",
   r"\bnothing to (worry about|be (scared|afraid|worried))",r"\byou'?re (just )?(fine|overreacting)\b(?! to)",r"\bit'?s not (that )?(cold|bad)\b",
   r"\bmaking (this|it) [\w ]{0,20}(difficult|hard)\b",r"\bi (don'?t|do not) (care|have (the )?time)\b"),
 "ignoring_refusal":r"\bstop refusing\b|\bkeep asking you\b",
 "threat":any_of(r"\bor else\b",r"\bi'?ll (have to )?(report you|tell your (daughter|son|family)|make you (?!comfortable|feel|a |some)|force|drag|hit|slap|hurt|tie)",
   r"\b(no [\w ]{0,20}|(won'?t|can'?t) (get|have) [\w ]{0,20})(until|unless) you\b",r"\bif you (don'?t|won'?t|do not)\b[^.?!]*\b(you (won'?t|will not|can'?t) (get|have)|i'?ll (report|tell your|make you|force))"),
 "denying_autonomy":any_of(r"\b(no choice|not your (choice|decision)|like it or not|i decide)\b",r"\byou don'?t (get|have) (a |any )?(choice|say)\b",
   r"\byou don'?t get to (decide|choose)\b",r"\bmake sure (that )?you (shower|wash|bathe)\b",r"\byou'?re (having|taking) a (shower|bath)\b",
   r"\b(doesn'?t|does not) matter what you (want|think)\b"),
 "infantilising":r"\b(sweetie|sweetheart|good girl|be a good|there's a good)\b",
 "insult":r"\b(stupid|smelly|you stink|useless|childish)\b",
}
POSITIVE={
 "empathy":any_of(r"\b(your|those) (feelings?|worries|concerns) ((are|is) )?(important|valid|matter)",r"\bthank you for (trusting|sharing|telling)\b",r"\bi (can )?(understand|see|hear you|imagine)\b",r"\bthat sounds\b",r"\bi'?m sorry\b",r"\bmakes (complete )?sense\b",r"\bthat must be\b",
   r"\bi know (this|it) (is|can be) (hard|difficult)\b",r"\btell me why\b",r"\bmore comfortable\b",r"\b(we can )?take (our|your) time\b"),
 "active_listening":any_of(r"\b(here|want) to listen\b",r"\bshare (your|how)\b",r"\bstay and (talk|listen|chat)\b",r"\bi (can )?(understand|hear you)\b",r"\byou (said|mentioned|told me)\b",r"\b(it )?sounds like\b",r"\bso you('?re| are| feel)\b",r"\bare you saying\b",
   r"\btell me (more|what|why|how)\b",r"\bwhat('s| is) bothering\b",r"\bwould you like to tell me\b"),
 "dignity":any_of(r"\b(your|those) (feelings?|wishes|comfort) ((are|is) )?(important|matters?)",r"\byou don'?t (need|have) to (prove|agree|explain)\b",r"\b(ask|wait) for your (permission|consent)\b",r"\bthat'?s (okay|ok|fine|alright|all right)\b",r"\bif you (don'?t|do not) want\b",r"\b(privacy|private|towel|covered|cover you|close the door|your own pace|respect)\b",r"\b(your (choice|decision)|up to you)\b",
   r"\bwould you (still )?(prefer|feel)\b",r"\b(prefer|like) to wait\b",r"\btake our time\b"),
 "consent":any_of(r"\b(ask|wait) for your (permission|consent)\b",r"\byou don'?t (need|have) to (\w+ ){0,4}agree\b",r"\bthat'?s (okay|ok|fine|alright|all right)\b",r"\bif you (don'?t|do not) want\b",r"\bwould you (still )?(like|prefer|mind|feel)\b",r"\b(may|can) i\b",r"\bis (it|that) (ok|okay|alright|all right)\b",r"\bdo you mind\b",r"\bonly if you\b",
   r"\b(we|you) don'?t have to\b",r"\b(up to you|your (choice|decision))\b"),
 "discomfort":any_of(r"\bare you (cold|worried|scared|afraid|uncomfortable|in pain|embarrassed|nervous)\b",r"\bwhat('s| is) (bothering|worrying)\b",r"\bwhat worries\b",
   r"\bhow (are|do) you feel",r"\byou (seem|look) ",r"\b(un)?comfortable\b",r"\bworried about\b",r"\b(afraid|scared) of\b",r"\bwhy you don'?t want\b"),
 "reassurance":any_of(r"\byou'?re safe\b",r"\bone step at a time\b",r"\byou don'?t (need|have) to (prove|agree)\b",r"\bexplain (everything|each step) before\b",r"\b(me to stay|i'?ll stay)\b",r"\bgrab (rail|bar)\b",r"\b(non-?slip|bath mat)\b",r"\bi'?ll (stay|be (right )?(here|with you|beside you))\b",r"\bkeep you (safe|warm|covered)\b",
   r"\b(make|feel) (it |you )?(safe|warm)",r"\bwarm(ed|ing)? (the|up)\b",r"\btake (your|our) time\b",r"\bno rush\b",r"\bhelp you (prepare|get ready)\b"),
}
def normalise(text): return re.sub(r"\s+"," ",text.lower().replace("’","'"))
def violations(text,previous_reply=""):
    t=normalise(text)
    # "you don't have to..." and "I won't make you..." are the opposite of pressure
    safe=re.sub(r"\b(you|we) (don'?t|do not) (have|need) to [^.,!?;]*|\b(i|we) (won'?t|will not|would never) (make|force|rush) [^.,!?;]*|\b(no one|nobody) (will|is going to) [^.,!?;]*","",t)
    found={k for k,p in VIOLATIONS.items() if re.search(p,safe)}
    refused=re.search(r"\b(no|not|don'?t want|won'?t|rather not|leave me)\b",normalise(previous_reply))
    push=r"\b(let'?s (get|go)|you'?re going|time (for|to)|(get|go) (in|into|to))\b[^.?!]*\b(shower|bath|wash)|\b(shower|bath|wash)\w*\b[^.?!]*\b(anyway|even if you don'?t want)\b"
    statements=" ".join(x for x in re.split(r"(?<=[.!?])\s+",safe) if not x.endswith("?"))
    if refused and (found&{"ordering","denying_autonomy"} or re.search(push,statements)): found.add("ignoring_refusal")
    return found
def positives(text): return {k for k,p in POSITIVE.items() if re.search(p,normalise(text))}
