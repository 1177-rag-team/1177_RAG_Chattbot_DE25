import base64  # NEW
import binascii  # NEW

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from backend.data_models import (  # NEW: Letter*
    ChatRequest,
    ChatResponse,
    LetterRequest,
    LetterResponse,
)
from backend.letter import UnreadableLetterError, explain_letter  # NEW
from backend.rag import chat
from backend.retrieval import KnowledgeBaseMissingError

app = FastAPI(title="1177 care navigator")


@app.exception_handler(KnowledgeBaseMissingError)
async def knowledge_base_missing(request: Request, error: KnowledgeBaseMissingError):
    return JSONResponse(status_code=503, content={"detail": str(error)})

""" The photo arrives as base64 text inside JSON (your plan: "stays in memory, no temp file on disk"). This turns
 it back into image bytes. Broken data gives a clear 400 instead of a crash. It's a separate function reused for audio"""
def decode_base64(data: str) -> bytes:          # NEW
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


@app.post("/letter/explain", response_model=LetterResponse)   # NEW
async def letter_endpoint(request: LetterRequest):
    try:
        return await explain_letter(decode_base64(request.image_base64))
    except UnreadableLetterError as error:  #returns 422 error witha friednly mssg "kunde inte läsa instead of crashing"
        raise HTTPException(status_code=422, detail=str(error))
