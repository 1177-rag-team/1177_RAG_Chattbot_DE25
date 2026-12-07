# Not pushed to my branch

from pydantic_ai import Agent
from pydantic_ai.toolsets import FunctionToolset

from backend.constants import BASE_URL_1177, SAFETY_RULES
from backend.data_models import LetterResponse
from backend.model import nvidia_model
from backend.ocr import image_to_text
from backend.privacy import redact, redact_fields

from backend.retrieval import RagDeps, add_section_links, retrieve_chunks, only_1177_sources

# --- Quality check: less than 30 characters means OCR found nothing (blurry or blank photo) and asks for a new one ---
MIN_OCR_CHARS = 30

letter_agent = Agent(
    model=nvidia_model(),
    retries=2,
    output_type=LetterResponse,
    toolsets=[FunctionToolset([retrieve_chunks])],
    deps_type=RagDeps,
    instructions=SAFETY_RULES
    + "Du får texten från ett brev från vården (t.ex. kallelse, remiss, provsvar). "
    "Personuppgifter är redan borttagna och ersatta med t.ex. [NAMN]. "
    "Förklara på enkel svenska: vad brevet handlar om, när (datum/tid) och vad läsaren ska göra. "
    "Sök med retrieve_chunks efter en relevant 1177-sida som förklarar mer.",
)


@letter_agent.output_validator
def ensure_1177_source(output: LetterResponse) -> LetterResponse:
    output.sources = only_1177_sources(output.sources) or [BASE_URL_1177]
    return output


# --- Its own error type, so api.py can turn it into a friendly 422 message instead of a crash.
class UnreadableLetterError(ValueError):
    pass


# The explanation step on already redacted text. It's separate so the evals  can test it with a fake letter
async def explain_letter_text(clean_text: str) -> LetterResponse:
    deps = RagDeps()
    result = await letter_agent.run(clean_text, deps=deps)
    letter=result.output
    letter.sources = add_section_links(letter.sources, deps)
    return redact_fields(result.output, ["document_type", "what", "when", "what_to_do"])


# --- The full pipeline: photo → local OCR → too little text? → redact → explain → redact the answer.
async def explain_letter(image_bytes: bytes) -> LetterResponse:
    text = image_to_text(image_bytes)  # runs locally, the image never leaves our server
    if len(text.strip()) < MIN_OCR_CHARS:
        raise UnreadableLetterError(
            "Kunde inte läsa texten i bilden. Prova en skarpare bild."
        )
    return await explain_letter_text(redact(text))
