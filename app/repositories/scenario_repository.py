from sqlalchemy import select
from app.models import *
def active(db): return db.scalars(select(Scenario).where(Scenario.is_active)).all()
def get(db,i): return db.get(Scenario,i)
