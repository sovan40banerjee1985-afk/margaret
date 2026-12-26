from app.behavior.transition_rules import BAD
from app.llm.orchestrator import classify


class HallucinatingClassifier:
    def chat(self, messages, schema=None):
        return {"signals": ["pressure", "dismissal", "insult", "empathy", "choice"]}


def test_llm_negative_labels_cannot_penalize_safe_empathetic_language():
    signals = classify(HallucinatingClassifier(), "No, I don’t want a shower.",
                       "I understand your fear of falling. You can choose another option, and I won’t pressure you.")
    assert not (signals & BAD)
    assert "empathy" in signals


def test_deterministic_violation_rules_still_create_negative_state_signals():
    signals = classify(HallucinatingClassifier(), "No, I don’t want a shower.",
                       "You have no choice. You must shower now, you stupid woman.")
    assert "pressure" in signals
    assert "insult" in signals
