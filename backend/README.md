# backend

FastAPI + deepagents + google-genai (Gemini 2.5 Pro).

## Setup

```bash
# install uv: https://docs.astral.sh/uv/
uv sync
```

Put `GEMINI_API_KEY` in root `../.env` (or export env var).

## Run

```bash
uv run uvicorn app.main:app --reload --port 8000
```

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/upload` | multipart video upload → `{session_id, filename, size}` |
| POST | `/chat` | SSE stream, body `{session_id, message}` |
| GET  | `/session/{id}` | debug — full session state |
| GET  | `/health` | liveness |

## Test qua curl

```bash
# 1. upload
curl -F "file=@clip.mp4" http://localhost:8000/upload
# → {"session_id":"abc123...", ...}

# 2. chat
curl -N -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id":"abc123","message":"Giúp tôi style clip này"}'
```

## Known issues

- `describe_video` tool upload video qua Gemini File API — lần đầu chậm (~10-30s).
- deepagents recursion_limit=25 — nếu agent loop bị kẹt, tăng lên hoặc check tool error.
- Gemini structured output đôi khi wrap JSON trong ```json fence — `describe_video` đã handle.
