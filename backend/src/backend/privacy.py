"""Redact personal information using regex and optional Swedish NER."""

import os
import re
from functools import lru_cache


NER_MODEL = "KB/bert-base-swedish-cased-ner"
NER_LABELS = {"PER": "[NAMN]", "LOC": "[PLATS]"}
NER_MIN_SCORE = 0.6


# Redact email and personal numbers before matching phone numbers.
REGEX_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("[E-POST]", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    (
        "[PERSONNUMMER]",
        # 12 digits with century, 10 with -/+, or 10 not starting with 0.
        re.compile(r"\b(?:(?:19|20)\d{6}[-+]?\d{4}|\d{6}[-+]\d{4}|[1-9]\d{9})\b"),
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
    # Lazy import keeps regex-only runs lightweight.
    from transformers import pipeline

    return pipeline("ner", model=NER_MODEL, aggregation_strategy="simple")


def _ner_enabled() -> bool:
    return os.getenv("REDACT_NER", "1") != "0"


def redact_ner(text: str) -> str:
    """Replace detected person and place names."""
    ner = _ner_pipeline()
    redacted_lines = []
    for line in text.split("\n"):
        if not line.strip():
            redacted_lines.append(line)
            continue
        entities = [
            e for e in ner(line)
            if e["entity_group"] in NER_LABELS and e["score"] >= NER_MIN_SCORE
        ]
        # Replace from right to left to preserve offsets.
        for entity in sorted(entities, key=lambda e: e["start"], reverse=True):
            line = line[: entity["start"]] + NER_LABELS[entity["entity_group"]] + line[entity["end"] :]
        redacted_lines.append(line)
    return "\n".join(redacted_lines)


def redact(text: str) -> str:
    text = redact_regex(text)
    if _ner_enabled():
        text = redact_ner(text)
    return text


def redact_fields[T](model: T, fields: list[str]) -> T:
    return model.model_copy(update={f: redact(getattr(model, f)) for f in fields})