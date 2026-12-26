from fastapi import HTTPException as Err
from app.models import *
import hashlib
from datetime import timedelta,timezone
from sqlalchemy import select
def lookup(db,session_id,key,text):
    h=hashlib.sha256(text.encode()).hexdigest()
    rec=db.scalar(select(IdempotencyRecord).filter_by(session_id=session_id,idempotency_key=key))
    if rec and rec.request_hash!=h: raise Err(422,"Idempotency key reused with different content")
    return rec,h
def release_stale(db,session_id):
    busy=db.scalar(select(IdempotencyRecord).filter_by(session_id=session_id,status="processing"))
    if busy:
        stamp=busy.updated_at if busy.updated_at.tzinfo else busy.updated_at.replace(tzinfo=timezone.utc)
        if now()-stamp<timedelta(minutes=10): raise Err(409,"A reply is still being generated")
        busy.status="failed"; db.flush()
