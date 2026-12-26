from fastapi import HTTPException as Err
from app.models import *
from app.schemas.message import MessageOut
from app.core.exceptions import LLMError
from app.behavior.state_manager import update_state
from app.behavior.emotion_engine import unlocked
from app.llm import orchestrator,prompts
from app.repositories import memory_repository
from app.services import session_service,idempotency_service,memory_service,verification_service,safety_service
from app.services import trainer_service
from time import perf_counter

def pair(db,student,reply,llm=None):
    return {**{k:MessageOut.model_validate(v).model_dump(mode="json") for k,v in (("student",student),("margaret",reply))},
            "trainer":trainer_service.inspect(db,student.session_id,llm)}

def send(db,llm,session_id,text,key):
    s=session_service.get(db,session_id,lock=True)
    rec,h=idempotency_service.lookup(db,s.id,key,text)
    if rec and rec.status=="done": return rec.response_payload
    if s.status!="active": raise Err(409,"Session has ended")
    idempotency_service.release_stale(db,s.id)
    if rec:
        student=db.get(Message,rec.message_id); rec.status="processing"; rec.updated_at=now()
    else:
        last=s.messages[-1]
        student=Message(session_id=s.id,turn_number=last.turn_number+1,sequence_number=last.sequence_number+1,role="student",content=text)
        db.add(student); db.flush()
        rec=IdempotencyRecord(session_id=s.id,idempotency_key=key,request_hash=h,message_id=student.id); db.add(rec)
    db.commit()  # the student message survives model failure; no transaction during inference
    def stop(category,source):
        m=safety_service.escalate(db,session_id,student,rec.id,category,source)
        done=db.get(IdempotencyRecord,rec.id); done.status="done"; done.response_payload=pair(db,student,m,llm); db.commit()
        return done.response_payload
    hit=safety_service.check(text)
    if hit: return stop(hit,"student")
    try:
        s=session_service.get(db,session_id); mem=memory_repository.for_session(db,s.id); p=s.scenario.initial_persona
        history=[m for m in s.messages if m.sequence_number<student.sequence_number]
        saved=dict(mem.current_state); old=saved["values"]; known=saved["unlocked"]
        facts=list(mem.important_events); summary=mem.summary
        db.commit()
        classify_started=perf_counter(); signals=orchestrator.classify(llm,history[-1].content,text); classify_ms=round((perf_counter()-classify_started)*1000,1)
        state=update_state(old,signals,saved.get("signals",[]))
        known=unlocked(p["concerns"],state,signals,known)
        locked=[w for c in p["concerns"] if c["text"] not in known for w in c["words"]]
        chat=prompts.build(p,state,known,summary,facts,history,text)
        chat[0]["content"]+=memory_service.recall(p,saved.get("facts",[]))
        generation_started=perf_counter(); reply,retries,rejected=orchestrator.respond(llm,chat,state,locked); generation_ms=round((perf_counter()-generation_started)*1000,1)
        hit=safety_service.check(reply)
        if hit: return stop(hit,"margaret")
        s=session_service.get(db,session_id,lock=True); mem=memory_repository.for_session(db,s.id); rec=db.get(IdempotencyRecord,rec.id)
        if s.status!="active" or rec.status!="processing": raise Err(409,"Turn was superseded")
        m=Message(session_id=s.id,turn_number=student.turn_number,sequence_number=student.sequence_number+1,role="margaret",content=reply,
                  message_metadata={"state":state,"performance":{"llm_classification_ms":classify_ms,"llm_generation_ms":generation_ms}})
        db.add(m); db.flush()
        db.get(Message,student.id).message_metadata={"signals":sorted(signals),"state_before":old}
        verification_service.record(db,m.id,retries,rejected)
        memory_service.remember(mem,history,saved,state,known,signals,text,student.sequence_number,m.sequence_number)
        mem.current_state={**mem.current_state,"facts":memory_service.add_facts(saved.get("facts",[]),student,m)}
        rec.status="done"; rec.response_payload=pair(db,student,m,llm); db.commit()
        return rec.response_payload
    except LLMError:
        db.rollback(); db.get(IdempotencyRecord,rec.id).status="failed"; db.commit()
        raise Err(503,"The model is unavailable. Your message was saved; retry to continue.")
    except Exception:
        db.rollback(); db.get(IdempotencyRecord,rec.id).status="failed"; db.commit()
        raise
