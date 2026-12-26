import uuid
from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field,field_validator
from app.schemas.base import Out

class ResponseVerificationOut(Out):
    message_id:uuid.UUID; status:str; checks:list; failure_reason:str|None; regeneration_attempts:int
