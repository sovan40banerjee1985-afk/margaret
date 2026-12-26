from app.models import BenchmarkRun, Evaluation, Message
from app.repositories import memory_repository
from app.services import session_service
from app.schemas.message import to_meters
from sqlalchemy import select
from datetime import datetime, timezone

SIGNAL_REASONS = {
    "empathy": "Acknowledged Margaret's feelings.",
    "open_question": "Invited Margaret to share more.",
    "reflection": "Reflected Margaret's concern.",
    "choice": "Offered Margaret a choice.",
    "permission": "Asked permission before proceeding.",
    "reassurance": "Offered reassurance.",
    "privacy": "Addressed Margaret's privacy concern.",
    "pressure": "Applied pressure or urgency.",
    "dismissal": "Dismissed Margaret's concern or refusal.",
    "insult": "Used insulting language.",
}
STATE_KEYS = ("trust", "comfort", "anxiety", "frustration", "willingness")

def _reason(signals):
    reasons = [SIGNAL_REASONS[s] for s in signals if s in SIGNAL_REASONS]
    return " ".join(reasons[:2]) if reasons else "No recognized behavior signal; state did not change."

def inspect(db, session_id, llm=None):
    session = session_service.get(db, session_id)
    memory = memory_repository.for_session(db, session.id)
    initial = session.scenario.initial_state
    values = (memory.current_state or {}).get("values", initial) if memory else initial
    current = to_meters(values).model_dump()
    messages = db.scalars(select(Message).where(Message.session_id == session.id).order_by(Message.sequence_number)).all()
    by_sequence = {m.sequence_number: m for m in messages}
    changes = []
    prior = initial
    for reply in messages:
        state = (reply.message_metadata or {}).get("state") if reply.role == "margaret" else None
        if not state:
            continue
        student = by_sequence.get(reply.sequence_number - 1)
        signals = (student.message_metadata or {}).get("signals", []) if student else []
        before = to_meters(prior).model_dump()
        after = to_meters(state).model_dump()
        delta = {key: {"previous": before[key], "current": after[key]} for key in STATE_KEYS if before[key] != after[key]}
        changes.append({"sequence_number": reply.sequence_number, "changes": delta,
                        "reason": _reason(signals) if delta else "No state change occurred.", "signals": signals})
        prior = state
    facts = []
    for fact in ((memory.current_state or {}).get("facts", []) if memory else []):
        source = by_sequence.get(fact.get("seq"))
        if not source:
            continue
        facts.append({"content": fact.get("said", ""), "category": fact.get("category", "statement"),
                      "learned_at": source.created_at.isoformat(), "origin": "current session",
                      "status": "uncertain", "speaker": "Student" if fact.get("speaker") == "student" else "Margaret"})
    latest_perf = {}
    for reply in reversed(messages):
        if reply.role == "margaret":
            latest_perf = (reply.message_metadata or {}).get("performance", {})
            break
    model = getattr(llm, "model", None) if llm else None
    model_url = getattr(llm, "url", "") if llm else ""
    host = model_url.split("://")[-1].split("/")[0].split(":")[0].lower()
    inference = "Not measured" if not model_url else "local" if host in {"localhost", "127.0.0.1", "::1", "ollama"} else "external"
    history = changes[-6:]
    latest = history[-1] if history else {"changes": {}, "reason": "No state change has been recorded yet.", "signals": []}
    benchmark = db.scalar(select(BenchmarkRun).where(BenchmarkRun.status == "completed").order_by(BenchmarkRun.started_at.desc()).limit(1))
    evaluation = db.scalar(select(Evaluation).where(Evaluation.session_id == session.id))
    benchmark_summary = ({"run_id": str(benchmark.id), "model_name": benchmark.model_name,
        "started_at": benchmark.started_at.isoformat(), "dataset_version": benchmark.dataset_version,
        "summary": benchmark.summary} if benchmark else None)
    evaluation_summary = ({"overall_score": evaluation.overall_score,
        "criterion_scores": {key: {"score": value.get("score"), "explanation": value.get("explanation"),
            "evidence": value.get("evidence", [])} for key, value in evaluation.criterion_scores.items()}}
        if evaluation else None)
    started_at = session.started_at
    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)
    elapsed = max(0, int((datetime.now(timezone.utc) - started_at).total_seconds()))
    statistics = {"message_count": len(messages),
        "student_turns": sum(message.role == "student" for message in messages),
        "margaret_turns": sum(message.role == "margaret" for message in messages),
        "duration_seconds": elapsed, "session_status": session.status}
    return {"state": current, "latest_change": latest, "history": history, "facts": facts,
            "statistics": statistics,
            "performance": {"llm_generation_ms": latest_perf.get("llm_generation_ms"), "llm_classification_ms": latest_perf.get("llm_classification_ms"), "database_ms": None,
                            "api_response_ms": None, "stt_ms": None, "tts_ms": None,
                            "model_name": model or "Not measured", "inference": inference},
            "latest_benchmark": benchmark_summary, "session_evaluation": evaluation_summary}
