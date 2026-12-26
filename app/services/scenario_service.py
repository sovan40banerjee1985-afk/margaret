from fastapi import HTTPException as Err
from app.models import *
from app.repositories import scenario_repository as repo
from app.behavior.margaret_persona import PERSONA,STATE
def list_active(db): return repo.active(db)
def get(db,i):
    x=repo.get(db,i)
    if not x: raise Err(404,"Scenario not found")
    return x
def seed(db):
    if repo.active(db): return
    db.add(User(display_name="Local student"))
    db.add(Scenario(name="Margaret and the morning shower",slug="shower",difficulty="medium",
        description="Margaret, 82, does not want to take a shower this morning.",
        objective="Understand her concerns, protect her dignity and seek consent. Accepting a refusal is a valid outcome.",
        initial_state=STATE,initial_persona=PERSONA))
    db.commit()
