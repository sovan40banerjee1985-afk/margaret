from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.logging import setup
from app.db import SessionLocal
from app.api.v1.router import api
from app.api.v1.endpoints import health
from app.services import scenario_service
@asynccontextmanager
async def lifespan(app):
    setup()
    with SessionLocal() as db: scenario_service.seed(db)
    yield
app=FastAPI(title="Margaret",lifespan=lifespan)
app.include_router(api); app.include_router(health.router)

