import os
DATABASE_URL=os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL must be explicitly configured")
OLLAMA_BASE_URL=os.getenv("OLLAMA_BASE_URL","http://ollama:11434")
LLM_MODEL=os.getenv("LLM_MODEL","llama3.2:3b")

