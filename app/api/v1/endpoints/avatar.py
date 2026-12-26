from fastapi import APIRouter
from app.avatar import avatar_manager
router=APIRouter()
@router.get("/avatar/config")
def config(): return avatar_manager.config()
