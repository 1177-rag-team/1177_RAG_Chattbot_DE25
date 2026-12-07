# uv run uvicorn backend.api:app --reload

import base64
import binascii
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from backend.letter_explainer import UnreadableLetterError, explain_letter
from backend.rag import chat
from backend.retrieval import KnowledgeBaseMissingError
from backend.speech import SpeechNotConfiguredError, speech_to_text, text_to_speech
import logfire  # added on 26 11 30
from backend.privacy import redact

from backend.data_models import(
    ChatRequest, 
    ChatResponse, 
    LetterRequest, 
    LetterResponse,
    AudioRequest,
    SpeechRequest,
    SpeechResponse,
    Transcript,
) 

logfire.configure(
    service_name="backend", send_to_logfire="if-token-present"
)  
logfire.instrument_pydantic_ai(
    include_content=False, include_binary_content=False
)  

app = FastAPI(title="1177 care navigator")
# --- Safety ---
logfire.instrument_fastapi(app, request_attributes_mapper=lambda request, attributes: {})


@app.exception_handler(KnowledgeBaseMissingError)
async def knowledge_base_missing(request: Request, error: KnowledgeBaseMissingError):
    return JSONResponse(status_code=503, content={"detail": str(error)})


# --- The photo arrives as base64 text inside JSON (your plan: "stays in memory, no temp file on disk"). This turns
# it back into image bytes. Broken data gives a clear 400 instead of a crash. It's a separate function reused for audio"""
def decode_base64(data: str) -> bytes:  # NEW
    try:
        return base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(status_code=400, detail="Invalid base64 data")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    return await chat(request)


@app.post("/letter/explain", response_model=LetterResponse)
async def letter_endpoint(request: LetterRequest):
    try:
        return await explain_letter(decode_base64(request.image_base64))
    except UnreadableLetterError as error:  # returns 422 error witha friednly mssg "kunde inte läsa instead of crashing"
        raise HTTPException(status_code=422, detail=str(error))

# --- Azure AI speech part ---
@app.post("/speech/transcribe", response_model=Transcript)
async def transcribe_endpoint(request: AudioRequest):
    try:
        text = await speech_to_text(decode_base64(request.audio_base64))
    except SpeechNotConfiguredError as error:
        raise HTTPException(status_code=503, detail=str(error))
    return Transcript(text=redact(text))


@app.post("/speech/synthesize", response_model=SpeechResponse)
async def synthesize_endpoint(request: SpeechRequest):
    try:
        audio = await text_to_speech(request.text)
    except SpeechNotConfiguredError as error:
        raise HTTPException(status_code=503, detail=str(error))
    return SpeechResponse(audio_base64=base64.b64encode(audio).decode())