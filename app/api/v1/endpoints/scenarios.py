import uuid
from fastapi import APIRouter,Header,HTTPException
from app.api.dependencies import DB,LLM
router=APIRouter()
from app.schemas.scenario import ScenarioOut
from app.services import scenario_service as svc
@router.get("/scenarios",response_model=list[ScenarioOut])
def index(db:DB): return svc.list_active(db)
@router.get("/scenarios/{i}",response_model=ScenarioOut)
def show(i:uuid.UUID,db:DB): return svc.get(db,i)
