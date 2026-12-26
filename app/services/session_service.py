from fastapi import HTTPException as Err
from app.models import *
from app.repositories import session_repository as repo
from app.services import scenario_service,user_service
from app.behavior.margaret_persona import OPENING
from datetime import timezone
def get(db,i,lock=False):
    s=repo.get(db,i,lock)
    if not s: raise Err(404,"Session not found")
    return s
def create(db,scenario_id):
    sc=scenario_service.get(db,scenario_id)
    s=TrainingSession(user_id=user_service.me(db).id,scenario_id=sc.id); db.add(s); db.flush()
    db.add(SessionMemory(session_id=s.id,current_state={"values":sc.initial_state,"unlocked":[]}))
    db.add(Message(session_id=s.id,turn_number=0,sequence_number=1,role="margaret",content=OPENING))
    db.commit(); return s
def end(db,i):
    s=get(db,i,lock=True)
    if s.status=="active": s.status="completed"; s.ended_at=now(); db.commit()
    return s
def transcript(db,i):
    s=get(db,i)
    if s.status=="active": raise Err(409,"End the session before generating its transcript")
    messages=[{"id":str(m.id),"sequence_number":m.sequence_number,"speaker":"Student" if m.role=="student" else "Margaret",
               "content":m.content,"timestamp":m.created_at.isoformat()} for m in s.messages if m.role in ("student","margaret")]
    ended=s.ended_at or s.updated_at
    started=s.started_at
    if started.tzinfo is None: started=started.replace(tzinfo=timezone.utc)
    if ended.tzinfo is None: ended=ended.replace(tzinfo=timezone.utc)
    return {"session_id":str(s.id),"started_at":s.started_at.isoformat(),"ended_at":ended.isoformat(),
            "duration_seconds":max(0,int((ended-started).total_seconds())),"status":s.status,"messages":messages}
