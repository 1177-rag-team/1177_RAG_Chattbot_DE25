import base64
import os

import httpx

API_URL = os.getenv("API_URL", default="http://127.0.0.1:8000")
TIMEOUT = 120


class BackendError(Exception):
    pass

def to_base64(data: bytes) -> str:
    return base64.b64encode(data).decode()

def post(path: str, payload: dict) -> dict:
    try:
        response = httpx.post(f"{API_URL}{path}", json=payload, timeout=TIMEOUT)
    except httpx.HTTPError:
        raise BackendError("Kunde inte nå servern. Försök igen om en stund.")
    if response.is_error:
        raise BackendError(response.text)
    return response.json()


def ask_chat(messages: list[dict]) -> dict:
    return post("/chat", {"messages": messages})

def explain_letter(image: bytes) -> dict:
    return post("/letter/explain", {"image_base64": to_base64(image)})