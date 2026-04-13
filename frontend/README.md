# frontend

Next.js 15 App Router + TypeScript + Tailwind. Streaming chat qua SSE từ FastAPI backend.

## Setup

```bash
pnpm install    # hoặc npm install
cp .env.local.example .env.local
pnpm dev
```

Open http://localhost:3000

## Env

- `NEXT_PUBLIC_BACKEND_URL` — FastAPI URL (default `http://localhost:8000`)

## Structure

```
app/
├── layout.tsx
├── page.tsx              # upload flow + chat layout
└── globals.css

components/
├── VideoUpload.tsx       # file input → POST /upload
└── Chat.tsx              # SSE stream từ /chat

lib/
└── types.ts
```

## UX flow (Week 1)

1. Landing → upload video
2. Upload done → split screen: video player (left) + chat (right)
3. Send message → SSE stream từ agent
4. Agent tự gọi tool `describe_video` ở turn đầu, sau đó `query_kb` / `propose_plan`

## Note

Chưa dùng Vercel AI SDK vì backend là FastAPI thuần (SSE đơn giản hơn). Nếu chuyển sang Next.js API route với LangChain JS sau này thì swap `Chat.tsx` sang `useChat()` được ngay.
