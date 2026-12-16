# Architecture

AgriVibe with the Case 3 (Safety Net) and Case 6 (Old and New Documents) extensions.

```mermaid
flowchart LR
  farmer([Farmer]) --> fe["Frontend (Gradio), port 7860, public"]
  fe --> be["Backend (FastAPI), port 8000, private"]
  subgraph Backend
    be --> inp["Input guards: moderation, override check, NIC and phone redaction"]
    inp --> orch["Orchestrator agent"]
    orch --> fo["FieldOracle (RAG agent)"]
    orch --> adv["Advisory agent"]
    fo --> search["search_knowledge: status not old by default, include_old for past questions"]
    search --> fence["DocumentFence: removes instruction-like text from passages"]
    adv --> dose["Dose range check"]
    orch --> outg["Output guard: NIC and phone redaction"]
  end
  search --> pine[("Pinecone: chunks with status and effective_from")]
  orch --> fs["FieldSat MCP server, port 8001, private"]
  fs --> ext["Satellite and weather data"]
  be --> oa["OpenAI models"]
  be -. "traces, NIC and phone masked" .-> lf["Langfuse"]
  outg --> fe
```