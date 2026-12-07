# --- Source: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/
 

import os
from xml.sax.saxutils import escape

import httpx

from backend.constants import SPEECH_LANGUAGE, SPEECH_VOICE

TIMEOUT = 30

class SpeechNotConfiguredError(RuntimeError):
    pass


def _credentials() -> tuple[str, str]:
    key, region = os.getenv("AZURE_SPEECH_KEY"), os.getenv("AZURE_SPEECH_REGION")
    if not key or not region:
        raise SpeechNotConfiguredError("Set AZURE_SPEECH_KEY and AZURE_SPEECH_REGION in .env")
    return key, region


async def speech_to_text(wav_bytes: bytes) -> str:
    """Short audio (< 60 s), 16 kHz mono wav -> text."""
    key, region = _credentials()
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"https://{region}.stt.speech.microsoft.com/speech/recognition/conversation/cognitiveservices/v1",
            params={"language": SPEECH_LANGUAGE},
            headers={
                "Ocp-Apim-Subscription-Key": key,
                "Content-Type": "audio/wav; codecs=audio/pcm; samplerate=16000",
            },
            content=wav_bytes,
        )
    response.raise_for_status()
    data = response.json()
    return data.get("DisplayText", "") if data.get("RecognitionStatus") == "Success" else ""
async def text_to_speech(text: str) -> bytes:
    """Text -> mp3 bytes. Wrapped in one function so the provider is easy to swap later."""
    key, region = _credentials()
    ssml = (
        f"<speak version='1.0' xml:lang='{SPEECH_LANGUAGE}'>"
        f"<voice name='{SPEECH_VOICE}'>{escape(text)}</voice></speak>"
    )
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1",
            headers={
                "Ocp-Apim-Subscription-Key": key,
                "Content-Type": "application/ssml+xml",
                "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
                "User-Agent": "care-navigator-1177",
            },
            content=ssml.encode("utf-8"),
        )
    response.raise_for_status()
    return response.content