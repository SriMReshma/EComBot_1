"""LiteLLM-style routing and fallback metadata."""

from __future__ import annotations

from config.settings import settings

COMPLEX_KEYWORDS = {
    "compare",
    "recommend",
    "complaint",
    "return",
    "cancel",
    "under",
    "budget",
    "best",
    "why",
}


def route_model(text: str) -> tuple[str, float, list[str]]:
    lowered = (text or "").lower()
    trace: list[str] = []
    if settings.simulate_primary_timeout or "simulate primary timeout" in lowered:
        trace.append(f"primary route unavailable; fallback to {settings.fallback_model}")
        return settings.fallback_model, 0.0005, trace
    if any(keyword in lowered for keyword in COMPLEX_KEYWORDS):
        trace.append(f"route_hint=deep-support via LiteLLM group {settings.deep_model}")
        return settings.deep_model, 0.002, trace
    trace.append(f"route_hint=fast-faq via LiteLLM group {settings.fast_model}")
    return settings.fast_model, 0.0006, trace
