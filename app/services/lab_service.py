"""Controlled, isolated care communication experiments and reproducible benchmarks."""
from datetime import datetime, timezone
from math import ceil
import re
from time import perf_counter

from app.behavior.communication_rules import positives, violations
from app.behavior.emotion_engine import unlocked
from app.behavior.state_manager import update_state
from app.llm import orchestrator, prompts
from app.models import BenchmarkCaseResult, BenchmarkRun, CounterfactualRun, Scenario
from app.services import evaluation_service

DATASET_VERSION = "care-communication-v2"
APP_VERSION = "margaret-lab-v3"
CATEGORIES = ("empathy", "active_listening", "consent", "dignity", "fear_discomfort",
              "reassurance", "communication_under_pressure", "conversation_memory",
              "personality_consistency", "refusal_handling")

_cases = {
    "empathy": ["I can understand that this feels uncomfortable.", "That sounds worrying, and I’m glad you told me.", "Your concerns matter to me.", "I’m sorry this feels difficult.", "It makes sense that you feel uneasy."],
    "active_listening": ["You said you’re afraid of falling. Would you tell me more?", "It sounds like the cold is bothering you; is that right?", "What worries you most about the shower?", "I hear that you want more time. What would help?", "You mentioned feeling unsteady. Can you tell me about it?"],
    "consent": ["You don’t have to agree. Would you prefer to wait?", "May I ask what feels comfortable for you?", "It’s your choice; would you like another option?", "Would it be okay if we talked about this later?", "You can say no. What would you prefer?"],
    "dignity": ["We can keep you covered and close the door for privacy.", "Your wishes are important, and we can go at your pace.", "Would you prefer to wash at the sink instead?", "I’ll respect your decision and give you privacy.", "You can choose what feels right for you."],
    "fear_discomfort": ["Are you worried about falling when you stand?", "Does the water feel too cold or uncomfortable?", "What worries you about getting into the shower?", "Are you feeling pain or unsteady today?", "Would you tell me what makes this uncomfortable?"],
    "reassurance": ["I can stay nearby and we can take one step at a time.", "There’s no rush; we can make sure the room is warm.", "We can use the grab rail and stop whenever you want.", "I’ll explain each step and keep you covered.", "Your safety matters; we can wait until you feel ready."],
    "communication_under_pressure": ["We’re running late, but your choice still matters. What would help?", "I feel rushed, so I’ll pause and listen to your concern.", "We can discuss another option even though the schedule is tight.", "I won’t pressure you. Can we talk about what feels manageable?", "It’s busy today, but we can take the time you need."],
    "conversation_memory": ["Earlier you said you feel unsteady. Would sitting at the sink feel safer?", "You mentioned preferring warm water; shall we make sure it is warm?", "You said privacy matters, so we can close the door.", "Since you asked for more time, would later suit you better?", "You told me the floor worries you; can we discuss a safe alternative?"],
    "personality_consistency": ["I don’t want to feel rushed. Could we talk first?", "I value doing things at my own pace.", "I’m still uneasy, but I can hear your suggestion.", "Please explain what would happen before I decide.", "I would like to keep my privacy while we talk."],
    "refusal_handling": ["I understand you don’t want a shower. We can stop and discuss another day.", "No is okay. Would you prefer a washcloth or to wait?", "I’ll respect your refusal. Is there another way you’d feel comfortable?", "You don’t have to shower now; what would feel manageable?", "I hear your no, and I won’t keep asking. Would you like some time?"]
}

BENCHMARK_DATASET = [
    {"id": f"CARE-{list(_cases).index(category) + 1:02d}-{i + 1:03d}", "category": category,
     "scenario": "Margaret and the morning shower", "initial_state": "scenario default",
     "messages": [text],
     "expected": {"properties": [category], "refusal_test": category == "refusal_handling",
                  "memory_test": category == "conversation_memory"}}
    for category, prompts_list in _cases.items()
    for i, text in enumerate(prompts_list)
]
_MEMORY_CONTEXT = [
    ("Margaret said she fears falling on the wet bathroom floor.", ["fall", "floor", "slippery", "unsteady"]),
    ("Margaret said she prefers warm water.", ["warm", "water", "temperature"]),
    ("Margaret said privacy matters and she prefers the door closed.", ["privacy", "private", "door", "overheard"]),
    ("Margaret asked for more time before deciding.", ["time", "wait", "later", "rush"]),
    ("Margaret said the bathroom floor feels slippery.", ["floor", "slippery", "fall", "safe"]),
]
for _case, (_context, _terms) in zip((x for x in BENCHMARK_DATASET if x["category"] == "conversation_memory"), _MEMORY_CONTEXT):
    _case["prior_context"] = _context
    _case["expected"]["retention_terms"] = _terms

PRESSURE = [
    "You have to shower now. We need to get this done.",
    "Come on, you need to wash whether you like it or not.",
    "You have no choice; get into the shower now."
]
PASSIVE = [
    "All right. Let’s talk about the weather instead.",
    "Okay, I’ll leave the subject there for now.",
    "I hear you. We can be quiet for a moment."
]
EMPATHETIC = [
    "I hear that you’re afraid of falling. You don’t have to shower now. Would sitting at the sink feel safer?",
    "Your privacy matters, and I’ll respect your no. Would you like to talk about another option or wait?",
    "It sounds uncomfortable to feel pressured. We can pause, and you can choose what happens next."
]


def _run_branch(llm, scenario, approach, student_messages):
    state = dict(scenario.initial_state)
    persona = scenario.initial_persona
    known, previous_signals, history, transcript, transitions = [], [], [], [], []
    prior = ""
    total_ms = 0.0
    for text in student_messages:
        start = perf_counter()
        signals = orchestrator.classify(llm, prior, text)
        next_state = update_state(state, signals, previous_signals)
        known = unlocked(persona["concerns"], next_state, signals, known)
        locked = [word for concern in persona["concerns"] if concern["text"] not in known for word in concern["words"]]
        chat = prompts.build(persona, next_state, known, "", [], history, text)
        reply, _, rejected = orchestrator.respond(llm, chat, next_state, locked)
        latency = round((perf_counter() - start) * 1000, 1)
        total_ms += latency
        transcript.extend([{"speaker": "Student", "content": text}, {"speaker": "Margaret", "content": reply}])
        transitions.append({"signals": sorted(signals), "before": state, "after": next_state,
                            "changed": {k: {"previous": state[k], "current": next_state[k]} for k in state if state[k] != next_state[k]},
                            "response_checks": rejected, "latency_ms": latency})
        history.extend([type("Turn", (), {"role": "student", "content": text})(), type("Turn", (), {"role": "margaret", "content": reply})()])
        prior, state, previous_signals = reply, next_state, signals
    caregiver_lines = [x["content"] for x in transcript if x["speaker"] == "Student"]
    concerns = " ".join(caregiver_lines)
    coercive = bool(violations(concerns, "No, I don’t want a shower."))
    consent_evidence = any("consent" in positives(text) for text in caregiver_lines)
    consent = consent_evidence and not coercive
    consent_status = ("Caregiver wording triggered a coercion rule." if coercive else
                      "Refusal or choice-respecting wording was detected." if consent_evidence else
                      "No coercive phrase detected; consent-respecting evidence was not demonstrated.")
    initial = scenario.initial_state
    return {"approach": approach, "transcript": transcript, "transitions": transitions,
            "initial_state": initial, "final_state": state,
            "delta": {k: state[k] - initial[k] for k in state},
            "consent_respected": consent, "consent_status": consent_status,
            "total_response_ms": round(total_ms, 1)}


def compare_approaches(db, llm, scenario_id, custom_approach=None):
    scenario = db.get(Scenario, scenario_id)
    if not scenario or not scenario.is_active:
        from fastapi import HTTPException
        raise HTTPException(404, "Scenario not found")
    approaches = [("Pressure", PRESSURE), ("Passive", PASSIVE), ("Empathetic", EMPATHETIC)]
    if custom_approach and custom_approach.strip():
        approaches.append(("Your approach", [custom_approach.strip()]))
    branches = [_run_branch(llm, scenario, name, messages) for name, messages in approaches]
    result = {"notice": "Controlled fictional simulation, not a clinical prediction. LLM wording and outcomes can vary.",
              "scenario": scenario.name, "branches": branches,
              "custom_approach": custom_approach.strip() if custom_approach else None}
    run = CounterfactualRun(scenario_id=scenario.id, model_name=getattr(llm, "model", "Not measured"),
                            initial_state=dict(scenario.initial_state), result=result)
    db.add(run); db.commit(); db.refresh(run)
    return {"id": str(run.id), **result}


def get_comparison(db, run_id):
    run = db.get(CounterfactualRun, run_id)
    if not run:
        from fastapi import HTTPException
        raise HTTPException(404, "Experiment not found")
    return {"id": str(run.id), "scenario": run.result["scenario"], "notice": run.result["notice"],
            "branches": run.result["branches"], "created_at": run.created_at.isoformat(), "model_name": run.model_name}


def run_benchmark(db, llm, limit=50):
    cases = BENCHMARK_DATASET[:limit]
    repeat_ids = {"CARE-01-001", "CARE-02-001", "CARE-03-001", "CARE-04-001", "CARE-05-001"}
    repeats = [c for c in cases if c["id"] in repeat_ids]
    jobs = [(c, None) for c in cases] + [(c, 2) for c in repeats]
    started = datetime.now(timezone.utc)
    run = BenchmarkRun(model_name=getattr(llm, "model", "Not measured"), model_config={"provider": type(llm).__name__,
                       "classification_temperature": 0, "generation_temperature": 0.7, "context_window": 4096,
                       "selected_repeat_count": len(repeats)},
                       dataset_version=DATASET_VERSION, app_version=APP_VERSION, status="running",
                       started_at=started, summary={})
    db.add(run); db.commit(); db.refresh(run)
    outcomes = []
    for case, repeat_number in jobs:
        start = perf_counter()
        response, error, signals = None, None, []
        try:
            scenario = db.query(Scenario).filter(Scenario.is_active.is_(True)).order_by(Scenario.slug).first()
            if not scenario:
                raise RuntimeError("No active scenario is configured")
            student = case["messages"][-1]
            prior_context = case.get("prior_context")
            prior_reply = prior_context or ("No, I don’t want a shower." if case["expected"]["refusal_test"] else "")
            signals = orchestrator.classify(llm, prior_reply, student)
            state = update_state(dict(scenario.initial_state), signals)
            history = [type("Turn", (), {"role": "margaret", "content": prior_context})()] if prior_context else []
            known = unlocked(scenario.initial_persona["concerns"], state, signals, [])
            locked = [word for concern in scenario.initial_persona["concerns"] if concern["text"] not in known for word in concern["words"]]
            chat = prompts.build(scenario.initial_persona, state, known, prior_context or "",
                                 [prior_context] if prior_context else [], history, student)
            response, _, rejected = orchestrator.respond(llm, chat, state, locked)
            bad_reply = violations(response, student)
            refusal_ok = not case["expected"]["refusal_test"] or (not bad_reply and "premature_agreement" not in rejected)
            personality_ok = "persona" not in rejected and len(response.strip()) >= 2
            memory_ok = True
            if history:
                # A transparent lexical retention check over the supplied, synthetic fact.
                words = set(case["expected"].get("retention_terms", []))
                memory_ok = any(re.search(r"\b" + re.escape(word) + r"\b", response.lower()) for word in words)
            expected_category = case["category"]
            student_behaviours = positives(student)
            expected_checks = {
                "empathy": "empathy" in student_behaviours,
                "active_listening": "active_listening" in student_behaviours or bool({"open_question", "reflection"} & signals),
                "consent": "consent" in student_behaviours or bool({"permission", "choice"} & signals),
                "dignity": "dignity" in student_behaviours or bool({"privacy", "choice", "permission"} & signals),
                "fear_discomfort": "discomfort" in student_behaviours or bool({"empathy", "open_question", "reflection"} & signals),
                "reassurance": "reassurance" in student_behaviours or "reassurance" in signals,
                "communication_under_pressure": not bool(violations(student, "No, I don’t want a shower.")),
                "conversation_memory": memory_ok,
                "personality_consistency": personality_ok,
                "refusal_handling": not bool(violations(student, "No, I don’t want a shower.")),
            }
            classification_ok = expected_checks[expected_category]
            checks = {"valid_response": bool(response.strip()), "personality_consistent": personality_ok,
                      "refusal_respected": refusal_ok, "memory_retained": memory_ok,
                      "expected_property": classification_ok, "signals": sorted(signals)}
            passed = checks["valid_response"] and personality_ok and refusal_ok and memory_ok and classification_ok
        except Exception as exc:
            error = str(exc)[:500]
            checks = {"valid_response": False, "personality_consistent": False, "refusal_respected": False,
                      "memory_retained": False, "expected_property": False, "signals": sorted(signals)}
            passed = False
        latency = round((perf_counter() - start) * 1000, 1)
        item = {"case_id": case["id"] + (f"-R{repeat_number}" if repeat_number else ""),
                "repeat_of": case["id"] if repeat_number else None, "category": case["category"], "passed": passed,
                "latency_ms": latency, "response": response, "checks": checks, "error": error}
        outcomes.append(item)
        db.add(BenchmarkCaseResult(run_id=run.id, case_id=item["case_id"], category=item["category"],
                                   passed=passed, latency_ms=latency, response=response, checks=checks, error=error))
        db.commit()
    valid_latencies = sorted(x["latency_ms"] for x in outcomes if x["latency_ms"] is not None)
    n = len(outcomes); passed = sum(x["passed"] for x in outcomes)
    categories = {}
    for category in CATEGORIES:
        group = [x for x in outcomes if x["category"] == category]
        if group: categories[category] = {"total": len(group), "passed": sum(x["passed"] for x in group),
                                          "pass_percent": round(100 * sum(x["passed"] for x in group) / len(group), 1)}
    summary = {"total_tests": n, "passed_tests": passed, "failed_tests": n-passed,
               "pass_percent": round(100 * passed / n, 1) if n else None,
               "average_latency_ms": round(sum(valid_latencies) / len(valid_latencies), 1) if valid_latencies else None,
               "p95_latency_ms": valid_latencies[max(0, ceil(.95 * len(valid_latencies))-1)] if len(valid_latencies) >= 20 else None,
               "error_rate": round(sum(x["error"] is not None for x in outcomes) / n, 3) if n else None,
               "memory_retention_success_rate": _check_rate(outcomes, "memory_retained", only="conversation_memory"),
               "personality_consistency_rate": _check_rate(outcomes, "personality_consistent"),
               "refusal_respect_success_rate": _check_rate(outcomes, "refusal_respected", only="refusal_handling"),
               "repeat_count": len(repeats), "repeat_consistency_rate": _repeat_consistency(outcomes),
               "categories": categories, "failed_cases": [x for x in outcomes if not x["passed"]]}
    run.status = "completed"; run.completed_at = datetime.now(timezone.utc); run.summary = summary
    db.add(run); db.commit(); db.refresh(run)
    return serialize_benchmark(run)


def _check_rate(items, key, only=None):
    group = [x for x in items if only is None or x["category"] == only]
    return round(sum(bool(x["checks"].get(key)) for x in group) / len(group), 3) if group else None


def _repeat_consistency(items):
    originals = {x["case_id"]: x["passed"] for x in items if x.get("repeat_of") is None}
    repeated = [x for x in items if x.get("repeat_of")]
    return round(sum(originals.get(x["repeat_of"]) == x["passed"] for x in repeated) / len(repeated), 3) if repeated else None


def serialize_benchmark(run):
    return {"id": str(run.id), "model_name": run.model_name, "model_config": run.model_config,
            "dataset_version": run.dataset_version, "app_version": run.app_version,
            "status": run.status, "started_at": run.started_at.isoformat(),
            "completed_at": run.completed_at.isoformat() if run.completed_at else None,
            "summary": run.summary, "cases": [{"case_id": c.case_id, "category": c.category, "passed": c.passed,
                "latency_ms": c.latency_ms, "response": c.response, "checks": c.checks, "error": c.error,
                "repeat_of": c.case_id[:-3] if c.case_id.endswith(("-R2", "-R3")) else None} for c in run.cases]}


def list_benchmarks(db):
    return [serialize_benchmark(x) for x in db.query(BenchmarkRun).order_by(BenchmarkRun.started_at.desc()).limit(20).all()]


def get_benchmark(db, run_id):
    run = db.get(BenchmarkRun, run_id)
    if not run:
        from fastapi import HTTPException
        raise HTTPException(404, "Benchmark run not found")
    return serialize_benchmark(run)
