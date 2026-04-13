"""Tools exposed to the agent. Week 1: describe_video + query_kb + propose_plan."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

from google import genai
from langchain_core.tools import tool

from .session import get_session

KB_ROOT = Path(__file__).resolve().parents[2] / "video-kb"

_client: genai.Client | None = None


def _gc() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    return _client


@tool
def describe_video(session_id: str) -> str:
    """Describe scenes in the uploaded video with timestamps.

    Returns JSON string with shape:
      {"duration_sec": int, "scenes": [{"start": float, "end": float, "description": str, "emotion_hint": str}]}

    Call this ONCE per session after the user uploads. Result is cached in session.scenes.
    """
    s = get_session(session_id)
    if s is None:
        return json.dumps({"error": f"session {session_id} not found"})
    if s.video_path is None:
        return json.dumps({"error": "no video uploaded for this session"})
    if s.scenes:
        return json.dumps({"cached": True, "scenes": s.scenes})

    client = _gc()
    f = client.files.upload(file=str(s.video_path))

    # Gemini File API needs PROCESSING → ACTIVE transition before use.
    deadline = time.time() + 180  # 3 min max
    while f.state.name == "PROCESSING" and time.time() < deadline:
        time.sleep(2)
        f = client.files.get(name=f.name)
    if f.state.name != "ACTIVE":
        return json.dumps({"error": f"file not ACTIVE, state={f.state.name}"})

    s.video_uri = f.uri

    prompt = """Phân tích video này cho short-video editing.
Output JSON duy nhất theo format:
{
  "duration_sec": <int>,
  "scenes": [
    {"start": <float_seconds>, "end": <float_seconds>, "description": "<vi: mô tả ngắn>", "emotion_hint": "<hai|awkward|hype|sad|wholesome|tension>"}
  ]
}
KHÔNG thêm text ngoài JSON. KHÔNG dùng markdown fence."""

    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[f, prompt],
    )
    raw = resp.text.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("\n", 1)[0]
        if raw.startswith("json"):
            raw = raw[4:].lstrip()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return json.dumps({"error": "could not parse Gemini JSON", "raw": raw[:500]})

    s.scenes = data.get("scenes", [])
    return json.dumps(data, ensure_ascii=False)


@tool
def query_kb(
    emotion: str | None = None,
    context: str | None = None,
    platform: str = "tiktok",
    asset_types: list[str] | None = None,
) -> str:
    """Query the video KB for relevant assets.

    emotion: hai | awkward | hype | sad | wholesome | tension
    context: fail | plot-twist | transition | reaction | outro | intro | reveal
    platform: tiktok | reels | shorts | all
    asset_types: subset of ["meme", "sound", "music", "joke"] — None = all

    Returns markdown excerpts from wiki/ filtered by the criteria.
    """
    chunks: list[str] = [f"# KB query: emotion={emotion} context={context} platform={platform}\n"]

    if emotion:
        p = KB_ROOT / "wiki" / "by-emotion" / f"{emotion}.md"
        if p.exists():
            chunks.append(f"## by-emotion/{emotion}\n{p.read_text()}")

    if context:
        p = KB_ROOT / "wiki" / "by-context" / f"{context}.md"
        if p.exists():
            chunks.append(f"## by-context/{context}\n{p.read_text()}")

    if platform and platform != "all":
        p = KB_ROOT / "wiki" / "by-platform" / f"{platform}.md"
        if p.exists():
            chunks.append(f"## by-platform/{platform}\n{p.read_text()}")

    if len(chunks) == 1:
        index = KB_ROOT / "wiki" / "INDEX.md"
        if index.exists():
            chunks.append(f"## INDEX\n{index.read_text()}")

    joined = "\n\n".join(chunks)

    if asset_types:
        lines = joined.splitlines()
        filtered = [
            ln for ln in lines
            if not ln.startswith("- **Type:**") or any(f"Type:** {t}" in ln for t in asset_types)
        ]
        joined = "\n".join(filtered)

    return joined


@tool
def propose_plan(session_id: str, plan_json: str) -> str:
    """Save an edit plan to the session. plan_json is a JSON string.

    Shape:
      {
        "style": "hai-fail",
        "operations": [
          {"type": "text_overlay", "start": 0, "end": 3, "text": "..."},
          {"type": "sound", "asset_id": "sound-bruh-classic", "start": 14.0},
          {"type": "meme_overlay", "asset_id": "meme-side-eye-chloe", "start": 15.5, "end": 18.0},
          {"type": "music_bed", "asset_id": "music-aesthetic-lo-fi", "volume": 0.3}
        ]
      }

    Returns confirmation + summary. Actual render is Week 2.
    """
    s = get_session(session_id)
    if s is None:
        return json.dumps({"error": f"session {session_id} not found"})
    try:
        plan = json.loads(plan_json)
    except json.JSONDecodeError as e:
        return json.dumps({"error": f"invalid JSON: {e}"})

    s.edit_plan = plan
    return json.dumps({
        "ok": True,
        "style": plan.get("style"),
        "num_operations": len(plan.get("operations", [])),
        "note": "Render chưa implement (Week 2). Plan đã save.",
    }, ensure_ascii=False)


TOOLS: list[Any] = [describe_video, query_kb, propose_plan]
