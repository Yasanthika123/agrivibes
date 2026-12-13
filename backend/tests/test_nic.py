from agrivibe.core.guardrails import redact_pii


def test_nic_numbers_are_redacted_in_both_formats():
    assert redact_pii("my NIC is 123456789V") == "my NIC is [REDACTED_NIC]"
    assert redact_pii("lower case 123456789x") == "lower case [REDACTED_NIC]"
    assert redact_pii("new NIC 200012345678 ok") == "new NIC [REDACTED_NIC] ok"


def test_a_nic_and_a_phone_in_one_message_are_both_hidden():
    masked = redact_pii("NIC 123456789V, call 0771234567")
    assert masked == "NIC [REDACTED_NIC], call [REDACTED_PHONE]"