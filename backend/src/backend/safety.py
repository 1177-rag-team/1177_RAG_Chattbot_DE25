# --- Deterministic emergency check that runs BEFORE any LLM call ---
# The idea is that in case of emergency, the LLM won't run and the "emergency message" will show up

from backend.constants import EMERGENCY_KEYWORDS


def is_emergency(text: str) -> bool:
    lowered = text.casefold()
    return any(keyword in lowered for keyword in EMERGENCY_KEYWORDS)
