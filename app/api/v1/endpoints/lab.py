import uuid
from fastapi import APIRouter
from app.api.dependencies import DB, LLM
from app.schemas.lab import BenchmarkRequest, CounterfactualRequest
from app.services import lab_service as svc

router = APIRouter(prefix="/lab", tags=["training-lab"])


@router.get("/benchmark-dataset")
def dataset():
    return {"version": svc.DATASET_VERSION, "total": len(svc.BENCHMARK_DATASET), "categories": list(svc.CATEGORIES),
            "cases": svc.BENCHMARK_DATASET}


@router.post("/counterfactual")
def compare(body: CounterfactualRequest, db: DB, llm: LLM):
    return svc.compare_approaches(db, llm, body.scenario_id, body.custom_approach)


@router.get("/counterfactual/{run_id}")
def get_comparison(run_id: uuid.UUID, db: DB):
    return svc.get_comparison(db, run_id)


@router.post("/benchmarks")
def run_benchmark(body: BenchmarkRequest, db: DB, llm: LLM):
    return svc.run_benchmark(db, llm, body.limit)


@router.get("/benchmarks")
def list_runs(db: DB):
    return svc.list_benchmarks(db)


@router.get("/benchmarks/{run_id}")
def get_run(run_id: uuid.UUID, db: DB):
    return svc.get_benchmark(db, run_id)
