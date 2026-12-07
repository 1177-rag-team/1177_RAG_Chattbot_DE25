# uv run pytest backend/tests/test_privacy.py
# uv run --directory backend pytest tests/test_privacy.py

import pytest

from backend.privacy import redact


@pytest.mark.parametrize(
    "text, placeholder",
    [
        ("Personnummer: 19121212-1212", "[PERSONNUMMER]"),
        ("pnr 121212-1212", "[PERSONNUMMER]"),
        ("pnr 191212121212", "[PERSONNUMMER]"),
        ("Ring 070-123 45 67", "[TELEFON]"),
        ("Ring 0701234567", "[TELEFON]"),
        ("Ring +46 70 123 45 67", "[TELEFON]"),
        ("Ring 08-123 456 78", "[TELEFON]"),
        ("Mejla anna.andersson@example.com", "[E-POST]"),
        ("123 45 Exempelstad", "[POSTNUMMER]"),
    ],
)
def test_redacts_personal_data(text, placeholder):
    assert placeholder in redact(text)


@pytest.mark.parametrize(
    "text",
    [
        "Ring 1177 för sjukvårdsråd eller 112 vid nödläge",
        "Besöket är 2027-01-14 kl. 09.30",
        "Läs mer på https://www.1177.se/sa-fungerar-varden/",
        "Avgiften är 400 kronor",
    ],
)
def test_keeps_non_personal_text(text):
    assert redact(text) == text