"""FastAPI entry. /upload + /chat SSE."""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import AsyncIterator

log = logging.getLogger("editor-agent")
DEBUG_STREAM = os.environ.get("DEBUG_STREAM", "1") == "1"

from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

load_dotenv(dotenv_path=Path(__file__).resolve().parents[2] / ".env")

from .agent import build_agent  # noqa: E402
from .session import create_session, get_session, get_or_create  # noqa: E402

UPLOADS = Path(__file__).resolve().parents[1] / "uploads"
UPLOADS.mkdir(exist_ok=True)

app = FastAPI(title="editor-agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_agent = None


def agent():
    global _agent
    if _agent is None:
        _agent = build_agent()
    return _agent


@app.post("/upload")
async def upload(file: UploadFile):
    if not file.filename:
        raise HTTPException(400, "no filename")
    s = create_session()
    dest = UPLOADS / f"{s.id}_{file.filename}"
    dest.write_bytes(await file.read())
    s.video_path = dest
    return {"session_id": s.id, "filename": file.filename, "size": dest.stat().st_size}


class ChatRequest(BaseModel):
    session_id: str
    message: str


@app.post("/chat")
async def chat(req: ChatRequest):
    s = get_or_create(req.session_id)
    # save raw user message to history (clean, no ctx prefix)
    s.messages.append({"role": "user", "content": req.message})

    # Build full conversation for the agent: prior turns clean, current turn w/ ctx.
    video_status = "UPLOADED" if s.video_path else "NOT_UPLOADED"
    scenes_known = "YES" if s.scenes else "NO"
    ctx_current = (
        f"[ctx session_id={req.session_id} video={video_status} "
        f"scenes_known={scenes_known}]\n\n"
        + req.message
    )
    messages_for_agent: list[dict[str, str]] = [
        {"role": m["role"], "content": m["content"]} for m in s.messages[:-1]
    ]
    messages_for_agent.append({"role": "user", "content": ctx_current})

    async def stream() -> AsyncIterator[dict]:
        accumulated = ""
        final_state = None
        try:
            async for event in agent().astream_events(
                {"messages": messages_for_agent},
                {"recursion_limit": 25},
                version="v2",
            ):
                kind = event["event"]
                if DEBUG_STREAM:
                    log.warning("[stream] kind=%s name=%s", kind, event.get("name"))

                if kind == "on_chat_model_stream":
                    chunk = event["data"]["chunk"]
                    raw = getattr(chunk, "content", "")
                    if DEBUG_STREAM:
                        log.warning(
                            "[stream]   chunk: content=%r addl=%r tool_calls=%r",
                            raw,
                            getattr(chunk, "additional_kwargs", None),
                            getattr(chunk, "tool_calls", None) or getattr(chunk, "tool_call_chunks", None),
                        )
                    text = raw
                    if isinstance(text, list):
                        parts = []
                        for p in text:
                            if isinstance(p, dict):
                                parts.append(p.get("text", "") or p.get("content", ""))
                            elif isinstance(p, str):
                                parts.append(p)
                        text = "".join(parts)
                    if text:
                        accumulated += text
                        yield {
                            "event": "message",
                            "data": json.dumps({"delta": accumulated}),
                        }
                elif kind == "on_tool_start":
                    yield {
                        "event": "tool",
                        "data": json.dumps({"tool": event["name"], "status": "start"}),
                    }
                elif kind == "on_tool_end":
                    yield {
                        "event": "tool",
                        "data": json.dumps({"tool": event["name"], "status": "end"}),
                    }
                elif kind == "on_chat_model_end":
                    if DEBUG_STREAM:
                        out = event["data"].get("output")
                        log.warning(
                            "[stream] model_end: response_metadata=%r",
                            getattr(out, "response_metadata", None),
                        )
                elif kind == "on_chain_end" and event.get("name") == "LangGraph":
                    final_state = event["data"].get("output")

            if DEBUG_STREAM:
                log.warning(
                    "[stream] end: accumulated_len=%d final_state=%s",
                    len(accumulated),
                    "yes" if final_state else "no",
                )
            # Fallback: if token streaming didn't fire, extract last AI message from final state
            if not accumulated and final_state:
                msgs = final_state.get("messages", []) if isinstance(final_state, dict) else []
                if DEBUG_STREAM:
                    for i, m in enumerate(msgs):
                        log.warning(
                            "[stream] state.msg[%d]: type=%r content=%r addl=%r",
                            i,
                            getattr(m, "type", None) or (m.get("type") if isinstance(m, dict) else None),
                            getattr(m, "content", None) or (m.get("content") if isinstance(m, dict) else None),
                            getattr(m, "additional_kwargs", None),
                        )
                for m in reversed(msgs):
                    mtype = getattr(m, "type", None) or (m.get("type") if isinstance(m, dict) else None)
                    mrole = getattr(m, "role", None) or (m.get("role") if isinstance(m, dict) else None)
                    if mtype == "ai" or mrole == "assistant":
                        content = getattr(m, "content", None) or (m.get("content") if isinstance(m, dict) else None)
                        if DEBUG_STREAM:
                            log.warning("[stream] fallback content=%r", content)
                        if isinstance(content, list):
                            parts = []
                            for p in content:
                                if isinstance(p, dict):
                                    parts.append(p.get("text", "") or p.get("content", ""))
                                elif isinstance(p, str):
                                    parts.append(p)
                            content = "".join(parts)
                        if content:
                            accumulated = content
                            yield {
                                "event": "message",
                                "data": json.dumps({"delta": accumulated}),
                            }
                            break

            s.messages.append({"role": "assistant", "content": accumulated})
            yield {"event": "done", "data": json.dumps({"full": accumulated})}
        except Exception as e:
            log.exception("stream error")
            yield {"event": "error", "data": json.dumps({"error": str(e)})}

    return EventSourceResponse(stream())


@app.get("/session/{sid}")
async def get_session_state(sid: str):
    s = get_session(sid)
    if s is None:
        raise HTTPException(404)
    return {
        "id": s.id,
        "video": str(s.video_path) if s.video_path else None,
        "scenes": s.scenes,
        "plan": s.edit_plan,
        "messages": s.messages,
    }


@app.get("/health")
async def health():
    return {"ok": True}
