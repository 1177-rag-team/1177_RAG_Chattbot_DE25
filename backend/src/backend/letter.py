# --- The letter explainer: photo -> local OCR -> redaction -> LLM explanation -> redaction ---

import logfire
from pydantic_ai import Agent, RunContext
from pydantic_ai.toolsets import FunctionToolset

from backend.constants import BASE_URL_1177
from backend.data_models import LetterResponse
from backend.model import nvidia_model
from backend.ocr import image_to_text
from backend.privacy import redact, redact_fields
from backend.prompts import get_prompt
# from backend.retrieval import only_1177_sources, retrieve_chunks # the one the guys have without RagDeps
from backend.retrieval import RagDeps, add_section_links, retrieve_chunks, only_1177_sources

# --- Less  than 30 characters means OCR found nothing useful (blurry or blank photo) 
# --- Will ask for a new photo, instead of guessing

MIN_OCR_CHARS = 30

letter_agent = Agent(
    model=nvidia_model(),
    name="letter_agent",
    retries=2,
    output_type=LetterResponse,
    toolsets=[FunctionToolset([retrieve_chunks])],
    deps_type=RagDeps,                                                          # guys don t have it
)


@letter_agent.instructions
def letter_instructions(ctx: RunContext[None]) -> str:
    return get_prompt("letter").text


@letter_agent.output_validator
def ensure_1177_source(output: LetterResponse) -> LetterResponse:
# --- A letter is always worth explaining, so instead of retrying we fall back to the start page
    output.sources = only_1177_sources(output.sources) or [BASE_URL_1177]
    return output


# --- Its own error type, so api.py can turn it into a friendly 422 message instead of crash ---
class UnreadableLetterError(ValueError):
    pass

# --- The explanation step on already redacted text. It's separate so the evals  can test it with a fake letter ---
async def explain_letter_text(clean_text: str) -> LetterResponse:
    """Explain an already redacted letter text (also used directly by the evals)."""
    deps = RagDeps()                                                            # guys don t have it
    prompt = get_prompt("letter")
    with logfire.span("letter explain", prompt_version=prompt.version):
        result = await letter_agent.run(clean_text, deps=deps)                  # guys don t have it
    letter = result.output                                                      # guys don t have it
    letter.sources = add_section_links(letter.sources, deps)                    # guys don t have it
    return redact_fields(result.output, ["document_type", "what", "when", "what_to_do"])

# --- The full pipeline: photo → local OCR → too little text? → redact → explain → redact the answer ---
async def explain_letter(image_bytes: bytes) -> LetterResponse:
    text = image_to_text(image_bytes)  # runs locally, the image never leaves our server
    if len(text.strip()) < MIN_OCR_CHARS:
        raise UnreadableLetterError("Kunde inte läsa texten i bilden. Prova en skarpare bild.")
    return await explain_letter_text(redact(text))
