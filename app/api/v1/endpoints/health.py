import uuid
from fastapi import APIRouter,Header,HTTPException
from app.api.dependencies import DB,LLM
router=APIRouter()
from sqlalchemy import text
@router.get("/health/live")
def live(): return {"status":"ok","evaluator":"evidence-rules-4"}
@router.get("/health/ready")
def ready(db:DB,llm:LLM):
    try:
        db.execute(text("select 1")); ok=llm.ready()
    except Exception: ok=False
    if not ok: raise HTTPException(503,"Database or model not ready")
    return {"status":"ready"}
