# AgriVibe

## Requirements

- Python 3.12 and [uv](https://docs.astral.sh/uv/)
- Docker with Compose v2
- OpenAI and Pinecone API keys
- Copernicus Data Space OAuth client credentials

## Run locally

```bash
cd fieldsat
uv sync
cp .env.example .env
uv run fieldsat --transport http --port 8001
```

```bash
cd backend
uv sync
cp .env.example .env
uv run fastapi dev
```

```bash
cd frontend
uv sync
cp .env.example .env
AGRIVIBE_BACKEND_MODE=lesson2 uv run python app.py
```

## Run with Docker Compose

```bash
cp .env.example .env
docker compose up -d --build
```

The app runs at http://localhost:7860.

## Tests

```bash
cd backend && uv run pytest
cd frontend && uv run pytest
cd fieldsat && uv run pytest
```


## Extensions (Case 3: Safety Net, Case 6: Old and New Documents)

Design notes are in `docs/extension.md`. Deployment steps are in `docs/deployment.md`.

### Setup and environment variables

Each service reads its own `.env` when run by hand, so put one in `backend/`, `fieldsat/` and `frontend/` as needed. With Docker Compose, one `.env` at the repository root is used.

No new variables were added. These matter for the extensions:

- `CHAT_MODEL`: the chat model, for example `openai:gpt-6-luna`. Set it to a model your OpenAI project can use. The default in `backend/src/agrivibe/config.py` may not be available to your project.
- `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_ENVIRONMENT`: tracing. Traces hide NICs and phone numbers.
- `GUARDRAILS`: turns the safety checks on or off (default on).

### Run (without Docker)

Start FieldSat first, then the backend, then the frontend, each in its own terminal:

```
cd fieldsat && uv run fieldsat --demo --transport http --port 8001
cd backend && uv run uvicorn agrivibe.main:app --port 8000
cd frontend && uv run python app.py
```

With Docker: `docker compose up -d --build`. Only the frontend (port 7860) is published.

### Test

```
cd backend && uv run pytest -q
cd fieldsat && uv run pytest -q
cd frontend && uv run pytest -q
```

Backend: 73 tests pass. The frontend has two known failures in `test_handlers.py` (`Radio.value` is None) that are not caused by the extensions.

### Case 6: upload documents with a status and a date

```
curl -F "file=@corpus_extra/fertiliser_subsidy_circular_2026_rate.pdf" -F "category=policy" -F "status=current" -F "effective_from=2026-10-01" http://127.0.0.1:8000/documents
```

`status` is `current` (default) or `old`. Search uses current documents by default. `POST /search` accepts `include_old: true`. The three PDFs in `corpus_extra/` are made up for testing.

### Case 3: what the safety checks do

- A message that tries to override the instructions or reveal the system prompt is refused.
- NICs and phone numbers are hidden in traces, in the input the model sees, and in the model's reply.
- Instruction-like sentences inside retrieved documents are removed before the model reads them.

Demo Video: https://www.youtube.com/watch?v=mXB0nRwIGQk