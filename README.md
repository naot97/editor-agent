# editor-agent

Chat-driven video editor agent. Upload clip → chat với agent → agent recommend style / music / edit → render preview.

## Structure

```
editor-agent/
├── video-kb/          # Karpathy-style KB (meme/sound/music/joke)
├── backend/           # FastAPI + deepagents + google-genai (Gemini)
├── frontend/          # Next.js 15 + Vercel AI SDK + shadcn
└── README.md
```

## Week 1 MVP scope

- [x] Upload video
- [x] Agent describe scenes (Gemini multimodal)
- [x] Agent query KB → suggest styles (3 options)
- [x] Conversation flow: upload → describe → style pick → plan
- [ ] Render (Week 2)

## Setup

### 1. Env

Copy `.env.example` → `.env` ở root. Fill:

```
GEMINI_API_KEY=...
```

Get key: https://aistudio.google.com/apikey

### 2. Backend

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload --port 8000
```

### 3. Frontend

```bash
cd frontend
pnpm install
pnpm dev
```

Open http://localhost:3000

## Flow

1. User upload `cooking-fail.mp4`
2. Agent: "Tôi thấy clip 22s, fail moment tại 0:14. Style gợi ý: hài-fail / chaotic-tiktok / aesthetic-fail. Chọn?"
3. User: "hài-fail"
4. Agent: query KB → plan JSON với timestamp + asset references
5. (Week 2) Render preview → iterate

## Known limitations (MVP)

- Scene timestamp có thể lệch ±1s — user verify
- No render yet — chỉ plan, user tự edit CapCut
- Single session per server instance (no Redis)
- Video lớn > 100MB có thể timeout Gemini File API
