"""The letter explainer: photo -> local OCR -> redaction -> LLM explanation -> redaction."""

import logfire
from pydantic_ai import Agent, RunContext
from pydantic_ai.toolsets import FunctionToolset

from backend.constants import BASE_URL_1177
from backend.data_models import LetterResponse
from backend.model import nvidia_model
from backend.ocr import image_to_text
from backend.privacy import redact, redact_fields
from backend.prompts import get_prompt
from backend.retrieval import only_1177_sources, retrieve_chunks

# les than 30 characters means OCR found nothing useful; i.e letter is blurry or blank
# asks for a new photo , instead of guessing
MIN_OCR_CHARS = 30

letter_agent = Agent(
    model=nvidia_model(),
    name="letter_agent",
    retries=2,
    output_type=LetterResponse,
    toolsets=[FunctionToolset([retrieve_chunks])],
)


@letter_agent.instructions
def letter_instructions(ctx: RunContext[None]) -> str:
    return get_prompt("letter").text


# a letter is always worth explaining so instead of retrying it falls back to the start page
@letter_agent.output_validator
def ensure_1177_source(output: LetterResponse) -> LetterResponse:
    # a letter is always worth explaining, so instead of retrying we fall back to the start page
    output.sources = only_1177_sources(output.sources) or [BASE_URL_1177]
    return output


# It's own error type, instead of crashing it returns an 422 friendly error message
class UnreadableLetterError(ValueError):
    pass


async def explain_letter_text(clean_text: str) -> LetterResponse:
    """Explain an already redacted letter text (also used directly by the evals)."""
    prompt = get_prompt("letter")
    with logfire.span("letter explain", prompt_version=prompt.version):
        result = await letter_agent.run(clean_text)
    return redact_fields(result.output, ["document_type", "what", "when", "what_to_do"])


# The full pipeline: photo → local OCR → too little text? → redact → explain → redact the answer --
async def explain_letter(image_bytes: bytes) -> LetterResponse:
    text = image_to_text(image_bytes)  # runs locally, the image never leaves our server
    if len(text.strip()) < MIN_OCR_CHARS:
        raise UnreadableLetterError(
            "Kunde inte läsa texten i bilden. Prova en skarpare bild."
        )
    return await explain_letter_text(redact(text))
