"""In-memory session store. MVP — swap for Redis in V2."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class Session:
    id: str
    video_path: Path | None = None
    video_uri: str | None = None
    scenes: list[dict[str, Any]] = field(default_factory=list)
    edit_plan: dict[str, Any] | None = None
    messages: list[dict[str, str]] = field(default_factory=list)


_sessions: dict[str, Session] = {}


def create_session() -> Session:
    sid = uuid.uuid4().hex[:12]
    s = Session(id=sid)
    _sessions[sid] = s
    return s


def get_session(sid: str) -> Session | None:
    return _sessions.get(sid)


def get_or_create(sid: str) -> Session:
    """Dev convenience: auto-create session by id if missing (no video attached)."""
    s = _sessions.get(sid)
    if s is None:
        s = Session(id=sid)
        _sessions[sid] = s
    return s
