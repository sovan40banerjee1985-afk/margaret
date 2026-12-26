import pytest
from app.behavior.communication_rules import violations
@pytest.mark.parametrize("text",["You don't have to shower right now.","I won't force you.","Nobody will make you."])
def test_reassuring_negations_are_not_coercion(text): assert not violations(text)
