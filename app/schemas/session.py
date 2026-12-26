import uuid
from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field,field_validator
from app.schemas.base import Out

class SessionIn(BaseModel): scenario_id:uuid.UUID
class SessionOut(Out):
    id:uuid.UUID; scenario_id:uuid.UUID; status:str; safety_status:str; started_at:datetime; ended_at:datetime|None
