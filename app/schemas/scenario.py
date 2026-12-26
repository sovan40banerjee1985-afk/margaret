import uuid
from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field,field_validator
from app.schemas.base import Out

class ScenarioOut(Out):
    id:uuid.UUID; name:str; slug:str; description:str; objective:str; difficulty:str
