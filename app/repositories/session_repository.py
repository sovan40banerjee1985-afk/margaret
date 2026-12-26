from sqlalchemy import select
from app.models import *
def get(db,i,lock=False):
    q=select(TrainingSession).where(TrainingSession.id==i)
    return db.scalar(q.with_for_update() if lock else q)
