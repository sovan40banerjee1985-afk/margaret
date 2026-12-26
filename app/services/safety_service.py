from app.models import *
from app.safety.rules import check,MESSAGE
from app.services import session_service
def escalate(db,session_id,student,record_id,category,source):
    s=session_service.get(db,session_id,lock=True)
    m=Message(session_id=s.id,turn_number=student.turn_number,sequence_number=student.sequence_number+1,role="system",content=MESSAGE)
    db.add(m); db.flush()
    db.add(SafetyEvent(session_id=s.id,message_id=student.id,category=category,source=source))
    db.add(ResponseVerification(message_id=m.id,status="safety_stop",checks=[category],failure_reason=category))
    s.safety_status="escalated"; s.status="completed"; s.ended_at=now()
    return m
