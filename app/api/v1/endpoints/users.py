import uuid
from fastapi import APIRouter,Header,HTTPException
from app.api.dependencies import DB,LLM
router=APIRouter()
from app.schemas.user import UserOut
from app.services import user_service as svc
@router.get("/users/me",response_model=UserOut)
def me(db:DB): return svc.me(db)
