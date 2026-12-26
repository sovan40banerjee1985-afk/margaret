import uuid
from fastapi import APIRouter,Header,HTTPException
from app.api.dependencies import DB,LLM
router=APIRouter()
from app.schemas.evaluation import EvaluationOut
from app.services import evaluation_service as svc
@router.post("/sessions/{i}/evaluation",response_model=EvaluationOut)
def create(i:uuid.UUID,db:DB,llm:LLM): return svc.evaluate(db,llm,i)
@router.get("/sessions/{i}/evaluation",response_model=EvaluationOut)
def show(i:uuid.UUID,db:DB,llm:LLM): return svc.get(db,llm,i)
