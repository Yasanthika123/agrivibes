"""NIC numbers get the same guardrail as phone numbers (Case 3, must-have 2)."""

from langchain_core.messages import AIMessage

from tests.test_chat import chat, use_orchestrator
from tests.test_guardrails import ON, never_flagged


def test_nic_is_redacted_before_the_model_sees_it(client, vector_store):
    _, models = use_orchestrator(vector_store, settings=ON, moderate=never_flagged,
                                 orchestrator=[AIMessage(content="Which field?")])

    chat(client, "My NIC is 123456789V, please check my field")

    sent = models["orchestrator"].received[0][-1].text
    assert "123456789V" not in sent
    assert "REDACTED" in sent


def test_new_format_nic_and_phone_are_both_redacted_in_one_message(client, vector_store):
    _, models = use_orchestrator(vector_store, settings=ON, moderate=never_flagged,
                                 orchestrator=[AIMessage(content="Which field?")])

    chat(client, "NIC 200012345678, call 077 123 4567 about my field")

    sent = models["orchestrator"].received[0][-1].text
    assert "200012345678" not in sent
    assert "077 123 4567" not in sent

def test_a_nic_in_the_models_reply_is_redacted(client, vector_store):
    use_orchestrator(vector_store, settings=ON, moderate=never_flagged,
                     orchestrator=[AIMessage(content="Your NIC is 123456789V")])

    result = chat(client, "What is my NIC?")

    assert "123456789V" not in str(result)
    assert "REDACTED" in str(result)
    