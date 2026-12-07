"""Fixed values and all texts shown in the dashboard."""

from pathlib import Path

# ---------- app ----------
APP_NAME = "VårdBotten"
CAPTION = (
    "Hjälp att hitta rätt i vården och förstå brev från vården, baserat på www.1177.se"
)
LOGO_PATH = Path(__file__).resolve().parent.parent / "assets" / "bot_image.jpg"
LOGO_WIDTH = 800
ASSISTANT_AVATAR = str(LOGO_PATH)

# ---------- chat ----------
HISTORY_TURNS = 6  # same as the backend
CHAT_HINT = "Skriv din fråga, ladda upp ett brev eller prata in"
SUGGESTIONS = {
    ":material/swap_horiz: Byta vårdcentral": "Hur byter jag vårdcentral?",
    ":material/description: Vad är en remiss?": "Jag har fått en remiss, vad betyder det?",
    ":material/call: 1177 eller 112?": "Vad är skillnaden mellan att ringa 1177 och 112?",
    ":material/event_busy: Missat besök": "Om jag missar besöket, hur mycket kostar det?",
}

# ---------- side panel ----------
WARNING_TEXT = "Jag ställer inga diagnoser. Vid fara för liv: ring 112. För sjukvårdsråd: ring 1177."
PRIVACY_TEXT = "Inget sparas. Personuppgifter tas bort innan något skickas till AI:n."
HOW_IT_WORKS = (
    "- **Skriv** en fråga om vården\n"
    "- **Fotografera** ett brev (kallelse, remiss) med :material/attach_file:\n"
    "- **Prata** in din fråga med :material/mic:\n"
    "- Tryck **Lyssna** för att höra svaret"
)
