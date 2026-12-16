# Deployment guide

This guide redeploys AgriVibe from scratch on a GitHub Codespace, a cloud machine that runs the same `compose.yaml` as a server would. Only the frontend (port 7860) is public. The backend (8000) and FieldSat (8001) stay private.

## What you need

- A GitHub account and this fork.
- An OpenAI key whose project can use the chat model you set in `CHAT_MODEL`, plus the embedding model.
- A Pinecone key.
- Copernicus client id and secret (for FieldSat).
- Langfuse public and secret keys (EU cloud, `https://cloud.langfuse.com`).

Never paste keys into chat, commits or screenshots. `.env` is git-ignored.

## Steps

1. **Create the Codespace.** On the fork, choose Code, then Codespaces, then Create codespace on main.
2. **Create `.env`.** In the Codespace terminal, run `cp .env.example .env`, then fill in the values. Also add these lines, which are not in the template:
   - `LANGFUSE_PUBLIC_KEY=...`
   - `LANGFUSE_SECRET_KEY=...`
   - `LANGFUSE_ENVIRONMENT=production`
   - `CHAT_MODEL=openai:<a model your OpenAI project can use>`
   Run `git status` and check that `.env` is not listed.
3. **Start the services.** Run `docker compose up -d --build`. The first build takes a few minutes.
4. **Check them.** Run `docker compose ps`. All three services should be `healthy`.
5. **Make the frontend public.** Open the Ports tab, right-click port 7860, choose Port Visibility, then Public. Ports 8000 and 8001 are not published by `compose.yaml`.
6. **Test from outside.** Open the forwarded address of port 7860 in a private window. GitHub shows a warning page once; choose Continue.
7. **Load the documents.** The backend writes to a shared Pinecone index. Upload the PDFs once, from any machine that runs the backend against the same index. For the Case 6 circulars:
   - `curl -F "file=@corpus_extra/fertiliser_subsidy_circular_2026_rate.pdf" -F "category=policy" -F "status=current" -F "effective_from=2026-10-01" http://127.0.0.1:8000/documents`
   - the same for `..._2025_old.pdf` with `status=old` and `effective_from=2025-10-01`
   - the same for `..._2024_old.pdf` with `status=old` and `effective_from=2024-10-01`
   Uploading the same file again does not add records.
8. **Verify.** Ask the deployed app: the current rate per hectare, the rate last season, and a question the documents do not cover. Check the traces in Langfuse.

## Keeping it running

A Codespace stops by itself after the idle timeout (30 minutes by default). Set a longer timeout at github.com/settings/codespaces. To start it again, open the Codespace, run `docker compose up -d`, and check that port 7860 is still Public. The link stays the same.

## Cost control

- Set a monthly budget on the OpenAI organization limits page, and an alert.
- Share the public link only with the assessor. Anyone who has the link can use your OpenAI key.
- The backend runs one worker with a call limit per request.

## Teardown

1. Delete the Codespace (github.com/codespaces).
2. Rotate the OpenAI, Pinecone, Copernicus and Langfuse keys.
3. Delete the Pinecone index if it is no longer needed.

## Troubleshooting

- `model_not_found` (403): the OpenAI project cannot use the model. Set `CHAT_MODEL` to a model it can use.
- `Could not reach the FieldSat MCP server`: start FieldSat first (or `docker compose up -d`).
- The link shows an error: the Codespace is asleep. Wake it as above.