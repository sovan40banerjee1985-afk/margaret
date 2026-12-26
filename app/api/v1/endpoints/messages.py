import uuid
from fastapi import APIRouter,Header,HTTPException
from app.api.dependencies import DB,LLM
router=APIRouter()
from app.schemas.message import MessageIn,MessageOut,TurnOut
from app.services import conversation_service,session_service,trainer_service
@router.post("/sessions/{i}/messages",response_model=TurnOut)
def create(i:uuid.UUID,body:MessageIn,db:DB,llm:LLM,idempotency_key:str=Header(min_length=8,max_length=100)):
    return conversation_service.send(db,llm,i,body.content,idempotency_key)
@router.get("/sessions/{i}/messages",response_model=list[MessageOut])
def index(i:uuid.UUID,db:DB,offset:int=0,limit:int=200):
    return session_service.get(db,i).messages[max(offset,0):][:max(1,min(limit,200))]
@router.get("/sessions/{i}/trainer")
def trainer(i:uuid.UUID,db:DB,llm:LLM): return trainer_service.inspect(db,i,llm)
