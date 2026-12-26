import json,httpx
from app.core.config import OLLAMA_BASE_URL,LLM_MODEL
from app.core.exceptions import LLMError
class Ollama:
    def __init__(self):
        self.url=OLLAMA_BASE_URL; self.model=LLM_MODEL
    def chat(self,messages,schema=None):
        body={"model":self.model,"messages":messages,"stream":False,"options":{"num_ctx":4096,"temperature":0 if schema else 0.7}}
        if schema: body["format"]=schema
        try:
            r=httpx.post(self.url+"/api/chat",json=body,timeout=120); r.raise_for_status()
            out=r.json()["message"]["content"]
            return json.loads(out) if schema else out.strip().strip('"')
        except (httpx.HTTPError,KeyError,ValueError) as e: raise LLMError(str(e)) from e
    def ready(self):
        tags=httpx.get(self.url+"/api/tags",timeout=3).json()["models"]
        return any(m["name"]==self.model for m in tags)

