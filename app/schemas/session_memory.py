import uuid
from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field,field_validator
from app.schemas.base import Out

class SessionMemoryOut(Out):
    summary:str; current_state:dict; important_events:list; recent_turn_count:int
