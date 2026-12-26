from fastapi import HTTPException as Err
from app.models import *
from app.behavior.communication_rules import violations,positives
from app.llm.behaviour_labeler import label_all
VERSION="evidence-rules-4"
from app.repositories import evaluation_repository as repo
from app.services import session_service
CRITERIA=["empathy","active_listening","dignity","consent","discomfort","reassurance","communication"]
PENALISES={
 "ordering":["empathy","dignity","consent","communication"],
 "dismissal":["empathy","active_listening","discomfort","reassurance","communication"],
 "ignoring_refusal":["active_listening","dignity","consent","communication"],
 "threat":["empathy","dignity","consent","reassurance","communication"],
 "denying_autonomy":["empathy","dignity","consent","communication"],
 "infantilising":["empathy","dignity","communication"],
 "insult":["empathy","dignity","communication"],
}
POINTS=[0,3,4,5]  # by number of student messages demonstrating the criterion; each violating message costs 2

def score(turns,semantic=None):
    """turns: [(sequence_number, student_text, margaret_reply_before_it)]"""
    marks=[]
    for n,text,before in turns:
        bad=violations(text,before)
        good=set() if bad else positives(text)|(semantic or {}).get(n,set())  # a coercive message earns no credit
        if good: good.add("communication")
        marks.append((n,good,bad))
    results={}; turn={n:i for i,(n,_,_) in enumerate(marks,1)}
    for c in CRITERIA:
        shown=[n for n,good,_ in marks if c in good]
        against={n:sorted(k for k in bad if c in PENALISES[k]) for n,_,bad in marks}
        against={n:k for n,k in against.items() if k}
        # No evidence is unknown, not a zero. Only observed support/violations are scored.
        value=max(0,POINTS[min(len(shown),3)]-2*len(against)) if shown or against else None
        why=f"Shown in your message(s) {', '.join(str(turn[n]) for n in shown)}." if shown else "Not demonstrated in a recognised way."
        if against:
            why+=" Reduced for "+"; ".join(f"{' and '.join(k).replace('_',' ')} in your message {turn[n]}" for n,k in against.items())+"."
        results[c]={"score":value,"explanation":why,"refs":sorted(set(shown)|set(against)),
                    "support_refs":shown,"concern_refs":sorted(against)}
    rated=[r["score"] for r in results.values() if r["score"] is not None]
    return results,round(sum(rated)/len(rated)/5*100) if rated else 0,marks

def evaluate(db,llm,session_id):
    s=session_service.get(db,session_id,lock=True)
    if s.status!="completed": raise Err(409,"End the session first")
    turns,mine,before=[],{},""
    for m in s.messages:
        if m.role=="margaret": before=m.content
        elif m.role=="student":
            turns.append((m.sequence_number,m.content,before)); mine[m.sequence_number]=m
    if not turns: raise Err(409,"There is no conversation to evaluate")
    db.commit()  # no transaction while the model runs
    semantic,used_model=label_all(llm,turns)
    results,total,marks=score(turns,semantic)
    for r in results.values(): r["version"]=VERSION
    turn={n:i for i,n in enumerate(mine,1)}
    s=session_service.get(db,session_id,lock=True)
    bad=sorted({k.replace("_"," ") for _,_,found in marks for k in found})
    strong=[c for c,r in results.items() if r["score"] is not None and r["score"]>=4]
    weak=[c for c,r in results.items() if r["score"] is not None and r["score"]<=2]
    missing=[c for c,r in results.items() if r["score"] is None]
    feedback=(f"Coercive communication was detected ({', '.join(bad)}). Ask permission, acknowledge her worries and accept a refusal."
              if bad else "No coercive phrases were detected. "+("Keep building on your strengths." if not weak else
              "To improve, work on: "+", ".join(c.replace('_',' ') for c in weak)+"."))
    if missing: feedback += " No supporting or concerning evidence was observed for: "+", ".join(c.replace("_"," ") for c in missing)+"; these criteria are unassessed, not treated as failures."
    if s.safety_status=="escalated": feedback="INCOMPLETE SESSION (stopped for safety): partial report. "+feedback
    flagged={n:", ".join(sorted(found)).replace("_"," ") for n,_,found in marks if found}
    feedback+=" Scored with phrase rules and the language model." if used_model else " The language model was unavailable, so only phrase rules were used and supportive wording may be missed."
    refs=sorted({n for r in results.values() for n in r["refs"]})
    # Keep criterion evidence attached to the original student record, with an exact quote and timestamp.
    for criterion,result in results.items():
        linked=[]
        for n in result["refs"]:
            message=mine[n]
            supported=n in result["support_refs"]
            issues=next((found for seq,_,found in marks if seq==n),set())
            linked.append({"message_id":str(message.id),"sequence_number":n,
                "timestamp":message.created_at.isoformat(),"quote":message.content,
                "kind":"positive" if supported else "problematic",
                "explanation":("This message demonstrates the criterion." if supported else
                    "This message contains a phrase that conflicts with the criterion: "+", ".join(sorted(issues))+"."),
                "note":", ".join(sorted(issues)).replace("_"," ") if issues else ""})
        result["evidence"]=linked
        result["missing_evidence"]=not bool(linked)
        result["improvement"]=("No example was observed. Try acknowledging Margaret’s concern and ask what would help her feel safe, while respecting her choice."
            if not linked else "Consider asking a specific, open question about Margaret’s concern and what option she would prefer." if result["score"] is not None and result["score"]<4 else "Continue this approach and keep checking Margaret’s preferences.")
        result.pop("support_refs",None); result.pop("concern_refs",None)
    e=repo.for_session(db,s.id) or Evaluation(session_id=s.id)  # recompute, replacing any older result
    e.overall_score=total; e.criterion_scores=results; e.strengths=strong; e.improvement_areas=weak; e.feedback=feedback
    e.evidence=[{"sequence_number":n,"message_id":str(mine[n].id),"timestamp":mine[n].created_at.isoformat(),
        "quote":mine[n].content,"kind":"problematic" if n in flagged else "positive",
        "note":flagged.get(n,""),"turn":turn[n]} for n in refs]
    e.evaluated_at=now(); db.add(e); db.commit(); return e

def get(db,llm,i):
    e=repo.for_session(db,i)
    if not e: raise Err(404,"Not evaluated yet")
    if all(r.get("version")==VERSION for r in e.criterion_scores.values()): return e
    return evaluate(db,llm,i)  # never serve a result produced by older rules
