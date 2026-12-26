from fastapi import APIRouter
from app.api.v1.endpoints import users,scenarios,sessions,messages,evaluations,voice,avatar,lab
api=APIRouter(prefix="/api/v1")
for m in (users,scenarios,sessions,messages,evaluations,voice,avatar,lab): api.include_router(m.router)

