from typing import Literal

from dotenv import load_dotenv
from lancedb.embeddings import get_registry
from lancedb.pydantic import LanceModel, Vector
from pydantic import BaseModel, Field

from backend.constants import BASE_URL_1177

load_dotenv()

embedding_model = get_registry().get("cohere").create(name="embed-multilingual-v3.0")


# ---------- vector database ----------
class Chunk(LanceModel):
    doc_id: str  # url slug, used to make ingestion idempotent
    url: str
    title: str
    section: str
    text: str = embedding_model.SourceField()
    vector: Vector(embedding_model.ndims()) = embedding_model.VectorField()  # type: ignore


# ---------- chat ----------
class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(
        description="recent conversation, last message is the new user question",
        min_length=1,
    )
    model_config = {
        "json_schema_extra": {
            "example": {
                "messages": [{"role": "user", "content": "Hur byter jag vårdcentral?"}]
            }
        }
    }


class ChatResponse(BaseModel):
    answer: str = Field(description="answer in simple Swedish, max about 6 sentences")
    sources: list[str] = Field(
        default_factory=list,
        description=f"urls to the 1177 pages the answer is based on, must start with {BASE_URL_1177}",
    )
    urgency_flag: bool = Field(
        default=False,
        description="true if the user may be in an emergency and should call 112",
    )


# ---------- letter explainer ----------
class LetterRequest(BaseModel):
    image_base64: str = Field(
        description="photo of the letter, base64 encoded (jpg/png)"
    )


class LetterResponse(BaseModel):
    document_type: str = Field(
        description="type of document, e.g. kallelse, remiss, provsvar"
    )
    what: str = Field(description="what the letter is about, in simple Swedish")
    when: str = Field(
        description="dates/times mentioned (appointment etc), or 'Inget datum angivet'"
    )
    what_to_do: str = Field(
        description="what the reader should do next, in simple Swedish"
    )
    sources: list[str] = Field(
        default_factory=list,
        description=f"relevant pages on 1177, must start with {BASE_URL_1177}",
    )


# ---------- speech ----------
class AudioRequest(BaseModel):
    audio_base64: str = Field(description="16 kHz mono wav, base64 encoded")


class Transcript(BaseModel):
    text: str = Field(description="transcribed text with personal data removed")


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=3000)


class SpeechResponse(BaseModel):
    audio_base64: str = Field(description="mp3 audio, base64 encoded")
