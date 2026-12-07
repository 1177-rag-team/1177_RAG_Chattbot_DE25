<<<<<<< HEAD
import os
import httpx
import base64
=======
import base64
import os

import httpx
>>>>>>> origin/dev

API_URL = os.getenv("API_URL", default="http://127.0.0.1:8000")
TIMEOUT = 120


<<<<<<< HEAD
# --- Ignore bancekdn issues ---
class BackendError(Exception):
    pass


def to_base64(data: bytes) -> str:
    return base64.b64encode(data).decode()


=======
class BackendError(Exception):
    pass

def to_base64(data: bytes) -> str:
    return base64.b64encode(data).decode()

>>>>>>> origin/dev
def post(path: str, payload: dict) -> dict:
    try:
        response = httpx.post(f"{API_URL}{path}", json=payload, timeout=TIMEOUT)
    except httpx.HTTPError:
        raise BackendError("Kunde inte nå servern. Försök igen om en stund.")
    if response.is_error:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise BackendError(str(detail))
    return response.json()

<<<<<<< HEAD

def ask_chat(messages: list[dict]) -> dict:
    return post("/chat", {"messages": messages})


def explain_letter(image: bytes) -> dict:
    return post("/letter/explain", {"image_base64": to_base64(image)})

=======
def ask_chat(messages: list[dict]) -> dict:
    return post("/chat", {"messages": messages})

def explain_letter(image: bytes) -> dict:
    return post("/letter/explain", {"image_base64": to_base64(image)})


>>>>>>> origin/dev
def transcribe(wav: bytes) -> str:
    return post("/speech/transcribe", {"audio_base64": to_base64(wav)})["text"]


def synthesize(text: str) -> bytes:
    return base64.b64decode(post("/speech/synthesize", {"text": text})["audio_base64"])