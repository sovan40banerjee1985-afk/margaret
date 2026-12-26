from sqlalchemy import select
from app.models import *
def first(db): return db.scalar(select(User))
