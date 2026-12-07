# uv run pytest backend/tests/test_safety.py

import pytest
from backend.safety import is_emergency


@pytest.mark.parametrize(
    "text",
    [
        "Min pappa har ont i bröstet",
        "Hon är MEDVETSLÖS",
        "Jag vill ta mitt liv",
        "he can't breathe",
    ],
)
def test_detects_emergency(text):
    assert is_emergency(text)


@pytest.mark.parametrize(
    "text",
    ["Vad är skillnaden mellan att ringa 1177 och 112?", "Hur byter jag vårdcentral?"],
)
def test_normal_questions_are_not_emergencies(text):
    assert not is_emergency(text)
