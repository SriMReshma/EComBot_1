"""PostgreSQL-backed durable conversation history from the Day 4 lab."""

from __future__ import annotations

import json
from typing import Any

from services.db import execute, query_all


def save_turn(session_id: str, user_id: str, role: str, content: str, tool_calls: list[dict[str, Any]] | None = None) -> None:
    execute(
        """
        INSERT INTO session_history (session_id, user_id, role, content, tool_calls)
        VALUES (%s, %s, %s, %s, %s::jsonb)
        """,
        (session_id, user_id, role, content, json.dumps(tool_calls or [])),
    )


def get_history(session_id: str) -> list[dict[str, Any]]:
    return query_all(
        """
        SELECT session_id, user_id, role, content, tool_calls, created_at
        FROM session_history
        WHERE session_id = %s
        ORDER BY created_at ASC
        """,
        (session_id,),
    )

