"""Prompt versioning.
All prompt versions live here in git (so every change goes through a pull request).
The active version is chosen with an env variable, e.g. PROMPT_VERSION_RAG=v1.
On top of that every prompt is registered as a Logfire managed variable, so it can be
overridden/rolled back from the Logfire UI without redeploying. The resolved version is
attached to the Logfire span of every request -> we can compare versions in evals."""

import os
from dataclasses import dataclass
from functools import cache

import logfire

from backend.constants import FALLBACK_ANSWER

# _COMMON_RULES --> are the rules every prompt will share, rag.py letter checks for this rules.
_COMMON_RULES = (
    "Du är en hjälpsam guide till den svenska vården och till webbplatsen www.1177.se.\n"
    "Regler:\n"
    "- Svara bara utifrån texterna du får från verktyget retrieve_chunks. Gissa aldrig.\n"
    f"- Om svaret inte finns i texterna, svara exakt: '{FALLBACK_ANSWER}'\n"
    "- Ställ aldrig diagnoser och ge inga medicinska bedömningar, bara förklaringar.\n"
    "- Vid tecken på akut fara: säg att personen ska ringa 112.\n"
    "- Upprepa aldrig personuppgifter (namn, personnummer, adresser, telefonnummer).\n"
    "- Ange alltid url:erna till de 1177-sidor du använt i 'sources'.\n"
)

# PROMPTS--> Each of these versions is the common rulse and they end with a task specification.
PROMPTS: dict[str, dict[str, str]] = {
    "rag": {
        "v1": _COMMON_RULES + "Svara kort och tydligt, max 6 meningar.",
        "v2": _COMMON_RULES
        + "Svara på enkel svenska som en nyanländ eller en äldre person förstår, max 6 meningar. "
        "Förklara svåra vårdord med vardagliga ord. Avsluta gärna med vad personen kan göra härnäst.",
    },
    "letter": {
        "v1": _COMMON_RULES
        + "Du får texten från ett brev från vården (t.ex. kallelse, remiss, provsvar). "
        "Personuppgifter är redan borttagna och ersatta med t.ex. [NAMN]. "
        "Förklara på enkel svenska: vad brevet handlar om, när (datum/tid) och vad läsaren ska göra. "
        "Sök med retrieve_chunks efter en relevant 1177-sida som förklarar mer.",
    },
}
# LATEST --> picks the latest version as the defult setting.
LATEST = {name: max(versions) for name, versions in PROMPTS.items()}

# Small container that holds the prompt.
@dataclass(frozen=True)
class Prompt:
    name: str        # "rag" or "letter"
    version: str     # "v2", or a Logfire label
    text: str        # the actual instructions

# Decide whiche version from git to use.
# Reads an environemt variable, if it's not set use LATEST[name].
@cache
def _local_version(name: str) -> str:
    version = os.getenv(f"PROMPTVERSION{name.upper()}", LATEST[name])
    if version not in PROMPTS[name]: # If the version is not raise a clear error.
        raise ValueError(f"Unknown prompt version {version!r} for {name!r}: {list(PROMPTS[name])}")
    return version

# Register the promt as a logfire managed variable called rag_instructions or letter_instruction.
@cache
def _managed_variable(name: str):
    return logfire.var(
        f"{name}_instructions",
        default=PROMPTS[name][_local_version(name)],
        description=f"System instructions for the {name} agent",
    )

# A version set remotely in the Logfire UI wins, otherwise the local git version
def get_prompt(name: str) -> Prompt:
    with _managed_variable(name).get() as resolved:
        remote = resolved.label or (f"remote-{resolved.version}" if resolved.version else None)
        return Prompt(name=name, version=remote or _local_version(name), text=resolved.value)
