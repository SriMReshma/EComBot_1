"""Redis-backed session state helpers from the Day 4 lab."""

from __future__ import annotations

import json
from typing import Any

from config.settings import settings
from shared.models import SessionState


def _client():
    try:
        import redis
    except ImportError as exc:
        raise RuntimeError("Install redis to use Redis session persistence.") from exc
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def save_session(state: SessionState) -> None:
    _client().set(f"ecombot:session:{state.session_id}", json.dumps(state.__dict__), ex=86400)


def load_session(session_id: str) -> SessionState:
    raw = _client().get(f"ecombot:session:{session_id}")
    if not raw:
        return SessionState(session_id=session_id)
    data: dict[str, Any] = json.loads(raw)
    return SessionState(**data)

