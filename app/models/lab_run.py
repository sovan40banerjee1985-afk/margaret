import uuid
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column as col, relationship
from app.core.base import Base, Row, J, now


class CounterfactualRun(Row, Base):
    __tablename__ = "counterfactual_runs"
    scenario_id: Mapped[uuid.UUID] = col(ForeignKey("scenarios.id", ondelete="RESTRICT"), index=True)
    model_name: Mapped[str] = col(String(160))
    dataset_version: Mapped[str] = col(String(40), default="approaches-v1")
    initial_state: Mapped[dict] = col(J)
    result: Mapped[dict] = col(J)


class BenchmarkRun(Row, Base):
    __tablename__ = "benchmark_runs"
    model_name: Mapped[str] = col(String(160))
    model_config: Mapped[dict] = col(J)
    dataset_version: Mapped[str] = col(String(40))
    app_version: Mapped[str] = col(String(40))
    status: Mapped[str] = col(String(16), default="completed")
    started_at: Mapped[datetime] = col(DateTime(timezone=True), default=now)
    completed_at: Mapped[datetime | None] = col(DateTime(timezone=True))
    summary: Mapped[dict] = col(J)
    cases: Mapped[list["BenchmarkCaseResult"]] = relationship(cascade="all, delete-orphan", order_by="BenchmarkCaseResult.case_id")


class BenchmarkCaseResult(Row, Base):
    __tablename__ = "benchmark_case_results"
    run_id: Mapped[uuid.UUID] = col(ForeignKey("benchmark_runs.id", ondelete="CASCADE"), index=True)
    case_id: Mapped[str] = col(String(40), index=True)
    category: Mapped[str] = col(String(40), index=True)
    passed: Mapped[bool] = col()
    latency_ms: Mapped[float | None] = col()
    response: Mapped[str | None] = col(Text)
    checks: Mapped[dict] = col(J)
    error: Mapped[str | None] = col(Text)
