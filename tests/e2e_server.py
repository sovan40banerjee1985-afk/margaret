"""API with a scripted Margaret, for the frontend flow test. Never used in production."""
import uvicorn
from app.db import engine
from app.models import Base
from app.main import app
from app.llm.client import get_llm
class Scripted:
    def chat(self,m,schema=None): return {"signals":[]} if schema else "No, not now."
app.dependency_overrides[get_llm]=lambda:Scripted()
Base.metadata.create_all(engine)
uvicorn.run(app,port=8765,log_level="warning")
