import uuid
from pydantic import BaseModel, Field


class CounterfactualRequest(BaseModel):
    scenario_id: uuid.UUID
    custom_approach: str | None = Field(default=None, min_length=1, max_length=1000)


class BenchmarkRequest(BaseModel):
    limit: int = Field(default=50, ge=1, le=50)
