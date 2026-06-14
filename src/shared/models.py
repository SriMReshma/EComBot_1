"""
models.py - Structured response objects shared across agents, UI, and tests.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentResponse:
    text: str
    agent: str
    intent: str
    model: str
    trace: list[str] = field(default_factory=list)
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    cards: list[dict[str, Any]] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    reasoning: list[str] = field(default_factory=list)
    blocked: bool = False
    blocked_reason: str | None = None
    cost_usd: float = 0.0


@dataclass
class SessionState:
    session_id: str = "local-session"
    customer_name: str | None = None
    last_order_id: str | None = None
    last_product_id: str | None = None
    last_agent: str | None = None
    turns: list[dict[str, Any]] = field(default_factory=list)
