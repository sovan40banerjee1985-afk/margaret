import uuid
from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field,field_validator,model_validator
from app.avatar.expression_controller import expression
from app.schemas.base import Out
from app.behavior.margaret_persona import STATE

class MessageIn(BaseModel):
    content:str=Field(min_length=1,max_length=1000)
    @field_validator("content")
    @classmethod
    def not_blank(cls,v):
        if not v.strip(): raise ValueError("blank message")
        # Preserve the student's exact original text after JSON decoding.
        return v
class Meters(BaseModel):
    trust:int; comfort:int; anxiety:int; frustration:int; willingness:int
def to_meters(state): return Meters(**{k:1+round(v*9/100) for k,v in {**STATE,**(state or {})}.items()})
class MessageOut(Out):
    id:uuid.UUID; sequence_number:int; role:str; content:str; created_at:datetime
    meters:Meters; expression:str
    @model_validator(mode="before")
    @classmethod
    def derive(cls,v):
        if isinstance(v,dict):  # stored idempotency payloads already carry these fields
            return {"meters":to_meters(None),"expression":"uneasy",**v}
        state=(v.message_metadata or {}).get("state")
        return {**{k:getattr(v,k) for k in ("id","sequence_number","role","content","created_at")},
                "meters":to_meters(state),"expression":expression(state)}
class TurnOut(BaseModel): student:MessageOut; margaret:MessageOut; trainer:dict|None=None
