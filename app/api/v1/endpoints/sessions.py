import uuid
from fastapi import APIRouter,Header,HTTPException
from app.api.dependencies import DB,LLM
router=APIRouter()
from app.schemas.session import SessionIn,SessionOut
from app.services import session_service as svc
@router.post("/sessions",response_model=SessionOut,status_code=201)
def create(body:SessionIn,db:DB): return svc.create(db,body.scenario_id)
@router.get("/sessions/{i}",response_model=SessionOut)
def show(i:uuid.UUID,db:DB): return svc.get(db,i)
@router.post("/sessions/{i}/end",response_model=SessionOut)
def end(i:uuid.UUID,db:DB): return svc.end(db,i)
@router.get("/sessions/{i}/transcript")
def transcript(i:uuid.UUID,db:DB): return svc.transcript(db,i)
