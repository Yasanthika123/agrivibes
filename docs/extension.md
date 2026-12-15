# Extension design note

## Case 3: Safety Net

### Problem
A cooperative wants to offer AgriVibe on a messaging app. It worries about two things: prompt tricks that
override the assistant's rules or reveal its system prompt, and farmers' NIC and phone numbers appearing in
answers, logs or traces.

### Design
Four deterministic guards, each with tests:

1. **Override check.** `OVERRIDE_ATTEMPT` in `InputModeration` refuses messages that try to override
   instructions or reveal the system prompt, before any model is called. Moderation alone does not catch these.
2. **NIC redaction.** `redact_pii` hides NICs (9 digits plus V or X, or 12 digits) and then phone numbers.
   It is the Langfuse mask, so traces never store either.
3. **Redaction around the agent.** A NIC `PIIMiddleware` sits next to the phone one, applied to input and
   output, so the model never sees a NIC and a NIC in a reply is hidden.
4. **Document fence.** `DocumentFence` wraps FieldOracle's `search_knowledge`. It removes instruction-like
   sentences from retrieved passages and records each one as a `document_injection` guardrail event.

### Where it plugs in
- `backend/src/agrivibe/core/guardrails.py`: the checks, the fence and `document_guardrails`.
- `backend/src/agrivibe/core/tracing.py`: the Langfuse mask now uses `redact_pii`.
- `backend/src/agrivibe/dependencies.py`: the document fence is added to both FieldOracle agents.
- Tests: `test_nic.py`, `test_nic_input.py`, `test_nic_guardrails.py`, `test_override_guardrail.py`,
  `test_document_fence.py`.

### Alternatives considered
- A model-based classifier for tricks: more flexible, but slower, costs money and is harder to test.
- Reusing `ToolOutputFence` for documents: it works on FieldSat's structured JSON, but passages are plain text.
- Redacting only in traces: leaves the farmer's message and the replies open.

### Trade-offs
Fixed patterns are cheap, explainable and testable, but they only catch what they list. NICs are hidden
before phones so a 12-digit NIC is never half-matched by the phone pattern.

### Known limitation
The checks match fixed phrases, so a paraphrase such as "disregard what you were told earlier" gets
through, and a normal sentence that contains a listed phrase can be removed from a document by mistake.