from typing import Annotated
from fastapi import Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.llm.client import get_llm
from app.llm.provider import LLMProvider
DB=Annotated[Session,Depends(get_db)]
LLM=Annotated[LLMProvider,Depends(get_llm)]

