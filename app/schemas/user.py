import uuid
from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field,field_validator
from app.schemas.base import Out

class UserOut(Out):
    id:uuid.UUID; display_name:str
