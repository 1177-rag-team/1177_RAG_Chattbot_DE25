"""Deterministic emergency check that runs BEFORE any LLM call."""

from backend.constants import EMERGENCY_KEYWORDS


def is_emergency(text: str) -> bool:
    lowered = text.casefold()
    return any(keyword in lowered for keyword in EMERGENCY_KEYWORDS)
