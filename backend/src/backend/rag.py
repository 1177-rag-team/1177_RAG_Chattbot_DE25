
from pydantic_ai import Agent, ModelRetry
from pydantic_ai.messages import ModelMessage, ModelRequest, ModelResponse, TextPart, UserPromptPart
from pydantic_ai.toolsets import FunctionToolset

from backend.constants import (
    BASE_URL_1177,
    EMERGENCY_ANSWER,
    FALLBACK_ANSWER,
    HISTORY_TURNS,
    MAX_DISTANCE,
    SAFETY_RULES,
)
from backend.data_models import ChatMessage, ChatRequest, ChatResponse
from backend.model import nvidia_model
from backend.privacy import redact, redact_fields
from backend.retrieval import only_1177_sources, retrieve_chunks, search_chunks
from backend.safety import is_emergency

rag_agent = Agent(
    model=nvidia_model(),
    retries=2,
    output_type=ChatResponse,
    toolsets=[FunctionToolset([retrieve_chunks])],
    instructions=SAFETY_RULES + "Svara på enkel svenska, max 6 meningar.",
)


def emergency_response() -> ChatResponse:
    return ChatResponse(answer=EMERGENCY_ANSWER, sources=[BASE_URL_1177], urgency_flag=True)


def fallback_response() -> ChatResponse:
    return ChatResponse(answer=FALLBACK_ANSWER, sources=[BASE_URL_1177])

"""  Runs on every LLM answer. It removes non-1177 links, and if no 1177 link is left, ModelRetry makes
 the LLM try again. It also turns any "vet inte"-style answer into the exact fixed text."""
@rag_agent.output_validator
def require_1177_source(output: ChatResponse) -> ChatResponse:
    if output.answer.strip().startswith(FALLBACK_ANSWER[:15]):  # "Det vet jag inte"
        return fallback_response()
    output.sources = only_1177_sources(output.sources)
    if not output.sources:
        raise ModelRetry(
            "Every answer must link to at least one www.1177.se page returned by retrieve_chunks. "
            f"If the texts don't contain the answer, reply with: {FALLBACK_ANSWER}"
        )
    return output


def to_model_messages(messages: list[ChatMessage]) -> list[ModelMessage]:
    return [
        ModelRequest(parts=[UserPromptPart(content=redact(m.content))])
        if m.role == "user"
        else ModelResponse(parts=[TextPart(content=m.content)])
        for m in messages
    ]


def is_out_of_scope(messages: list[ChatMessage]) -> bool:
    user_texts = [m.content for m in messages if m.role == "user"][-2:]
    hits = search_chunks(" ".join(user_texts), k=1)
    return not hits or hits[0]["_distance"] > MAX_DISTANCE


async def chat(request: ChatRequest) -> ChatResponse:
    messages = request.messages[-HISTORY_TURNS:]
    question = messages[-1].content

    # 1. emergency -> answer directly, no LLM
    if is_emergency(question):
        return emergency_response()

    # 2. nothing relevant in the knowledge base -> "vet inte", no LLM
    if is_out_of_scope(messages):
        return fallback_response()

    # 3. RAG agent, only redacted text reaches the LLM
    result = await rag_agent.run(redact(question), message_history=to_model_messages(messages[:-1]))

    # 4. output check before the answer is shown
    return redact_fields(result.output, ["answer"])
