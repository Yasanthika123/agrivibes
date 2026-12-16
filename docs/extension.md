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


## Case 6: Old and New Documents

### The problem

Subsidy rates change between seasons. FieldOracle could quote last season's circular with full confidence, because every document in the index looked equally valid.

### The design

- **Labels on every chunk.** `POST /documents` accepts `status` (`current` or `old`, default `current`) and `effective_from` (a date). Both are stored as Pinecone metadata on every chunk of the PDF.
- **No duplicates on re-upload.** The document id is the file name plus a short hash of the contents, and chunk ids are `<doc_id>-<n>`. The same file gives the same ids, so a second upload overwrites the first. A test checks that the record count does not change.
- **Current by default.** `search_chunks` adds the filter `status != old`. A switch, `include_old`, removes that filter. It is available on `POST /search` and on FieldOracle's `search_knowledge` tool.
- **The model decides when the question is about the past.** The tool description and the system prompt tell FieldOracle to set `include_old` only for questions about the past, and to treat "last season" or "the previous rate" as the most recent old circular.
- **Citations show the document and its date.** Each passage the model reads starts with a header: record id, file name, document id, status and effective date. The returned sources carry `doc_id`, `status` and `effective_from`.
- **Not covered.** When nothing matches, the agent returns `found: false` and the app answers that the documents do not cover the question. No number is invented.
- **Test data.** `corpus_extra/` holds three made-up circulars, each with a banner saying it is made up: FS/2026/07 (current, Rs 25,000 per hectare), FS/2025/11 (old, Rs 15,000) and FS/2024/09 (old, Rs 12,000).

### Where it plugs into AgriVibe

- `backend/src/agrivibe/db/vectorstore.py`: the `Status` type and the status filter in `search_chunks`.
- `backend/src/agrivibe/service/knowledge.py` and `backend/src/agrivibe/api/knowledge.py`: upload takes `status` and `effective_from`; search takes `include_old`.
- `backend/src/agrivibe/models/knowledge.py`: request and response fields.
- `backend/src/agrivibe/agents/fieldoracle/tools.py` and `prompts.py`: the `include_old` argument, the passage header and the prompt rules.
- `backend/src/agrivibe/service/answering.py`: sources carry the document id, status and date.
- `backend/tests/test_old_new.py`: four tests for the labels, no duplicates, the default and `include_old`.

### Alternatives considered

- **Filter on `status = current`.** Rejected, because documents uploaded before this change have no status label and would disappear from search. `status != old` keeps them.
- **A keyword list to detect questions about the past.** Rejected as the main method. A list cannot cover every way to ask. The cost is that the model can judge wrong.
- **Delete the old document when a new one is uploaded.** Rejected, because then the assistant could never answer a question about last season.
- **A separate Pinecone index for old documents.** Rejected as more to run and pay for, with no gain over a metadata filter.

### Trade-offs

- A metadata filter is simple and cheap, but the answer depends on the model setting `include_old` correctly.
- Keeping old documents lets the assistant answer questions about the past, but an old document can be mixed into an answer if the model sets the switch wrongly. The citation shows the status and date, so a reader can see it.

### Known limitation

The model decides when a question is about the past. On the deployed app the question "What is the current fertiliser subsidy rate?" first returned "not found" even though the right passage was retrieved, while "...rate per hectare?" worked. Also, `effective_from` is stored and shown but not used to rank two current documents, so the stretch goal (two current documents that disagree) is not built.