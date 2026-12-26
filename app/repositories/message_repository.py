from sqlalchemy import select
from app.models import *
def get(db,i): return db.get(Message,i)
