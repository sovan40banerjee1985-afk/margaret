import uuid
from datetime import datetime
from pydantic import BaseModel,ConfigDict,Field,field_validator
from app.schemas.base import Out

class EvaluationOut(Out):
    status:str; overall_score:int; criterion_scores:dict; strengths:list; improvement_areas:list; evidence:list; feedback:str
