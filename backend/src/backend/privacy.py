# --- Remove personal data BEFORE anything is sent to the LLM (and again on the LLM's answer) ---

# Two layers:
# regex for personnummer/samordningsnummer, e-mail, phone numbers, postnummer
# NER for KB/bert-base-swedish-cased-ner finds names (PER) and places (LOC)

# Set REDACT_NER=0 to only use the regex layer (e.g. in CI, where we don't download the model)

import os
import re
from functools import lru_cache

NER_MODEL = "KB/bert-base-swedish-cased-ner"
NER_LABELS = {"PER": "[NAMN]", "LOC": "[PLATS]"}
NER_MIN_SCORE = 0.6

# --- order matters: e-mail and personnummer are removed before the broader phone pattern runs
# re.compile() saves time, regex searches for a pattern, the method saves it into a Python regex object
# so that it can be reused directly without needing to be recreated each time
REGEX_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("[E-POST]", re.compile(r"\b[\w.+-]+@[\w-]+.[\w.-]+\b")),
    (
        "[PERSONNUMMER]",
        # --- 12 or 10 digits with -/+ separator, or 10 digits not starting with 0 ---
        re.compile(r"\b(?:(?:19|20)\d{6}[-+ ]?\d{4}|\d{6}[-+]\d{4}|[1-9]\d{9})\b"),
    ),
    ("[TELEFON]", re.compile(r"(?<![\w.])(?:\+46\s?|0)\d{1,3}(?:[\s-]?\d){5,8}(?!\w)")),
    ("[POSTNUMMER]", re.compile(r"\b\d{3}\s\d{2}\b(?!\s?\d)")),
]


def redact_regex(text: str) -> str:
    for placeholder, pattern in REGEX_PATTERNS:
        text = pattern.sub(placeholder, text)
    return text


@lru_cache(maxsize=1)
def _ner_pipeline():
    # --- imported: torch/transformers are heavy and not needed for the regex layer
    from transformers import pipeline

    return pipeline("ner", model=NER_MODEL, aggregation_strategy="simple")


def _ner_enabled() -> bool:
    return os.getenv("REDACT_NER", "1") != "0"


def redact_ner(text: str) -> str:
    # --- Replace PER/LOC entities. Runs line by line to stay below BERT's 512 token limit ---
    ner = _ner_pipeline()
    redacted_lines = []
    for line in text.split("\n"):
        if not line.strip():
            redacted_lines.append(line)
            continue
        entities = [
            e
            for e in ner(line)
            if e["entity_group"] in NER_LABELS and e["score"] >= NER_MIN_SCORE
        ]
        # --- Replace from the end so earlier offsets stay valid ---
        for entity in sorted(entities, key=lambda e: e["start"], reverse=True):
            line = (
                line[: entity["start"]]
                + NER_LABELS[entity["entity_group"]]
                + line[entity["end"] :]
            )
        redacted_lines.append(line)
    return "\n".join(redacted_lines)


def redact(text: str) -> str:
    text = redact_regex(text)
    if _ner_enabled():
        text = redact_ner(text)
    return text


def redact_fields[T](model: T, fields: list[str]) -> T:
    # --- Run redact() on selected string fields of a pydantic model (output check) ---
    return model.model_copy(update={f: redact(getattr(model, f)) for f in fields})
