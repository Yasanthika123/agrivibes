from types import SimpleNamespace

from agrivibe.core.guardrails import PIIMiddleware, orchestrator_guardrails


def test_the_orchestrator_hides_both_nic_and_phone_in_the_farmers_message():
    settings = SimpleNamespace(guardrails=True, max_model_calls=5, max_tool_calls=5)

    middleware = orchestrator_guardrails(settings, moderate=None)

    assert sum(isinstance(m, PIIMiddleware) for m in middleware) == 2