from sqlalchemy import select
from app.models import *
def for_session(db,i): return db.scalar(select(SessionMemory).filter_by(session_id=i))
