import logfire
from pydantic_ai import Agent, ModelRetry, RunContext
from pydantic_ai.messages import (
    ModelMessage,
    ModelRequest,
    ModelResponse,
    TextPart,
    UserPromptPart,
)
from pydantic_ai.toolsets import FunctionToolset

from backend.constants import (
    BASE_URL_1177,
    EMERGENCY_ANSWER,
    FALLBACK_ANSWER,
    HISTORY_TURNS,
    MAX_DISTANCE,
)
from backend.data_models import ChatMessage, ChatRequest, ChatResponse
from backend.model import nvidia_model
from backend.privacy import redact, redact_fields
from backend.prompts import get_prompt
from backend.retrieval import only_1177_sources, retrieve_chunks, search_chunks
from backend.safety import is_emergency

rag_agent = Agent(
    model=nvidia_model(),                            # the LLM (NVIDIA API).
    name="rag_agent",                                
    retries=2,                                       # retry up to 2 times if output.
    output_type=ChatResponse,                        # must return {answer, sources, urgency_flag}.
    toolsets=[FunctionToolset([retrieve_chunks])],   # the one tool it can call.
)

# Gives the agent it's system prompt.
@rag_agent.instructions
def rag_instructions(ctx: RunContext[None]) -> str:
    return get_prompt("rag").text

# Builds a fixed answer for emergencies.
def emergency_response() -> ChatResponse:
    return ChatResponse(answer=EMERGENCY_ANSWER, sources=[BASE_URL_1177], urgency_flag=True)

# Builds a standard response "Det vet jag inte." and link too 1177
def fallback_response() -> ChatResponse:
    return ChatResponse(answer=FALLBACK_ANSWER, sources=[BASE_URL_1177])

# Quality checks after LLM has answers and before the answer is accepted.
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

# Converts the frontend's chat history into sthe format pydantic-ai expects.
def to_model_messages(messages: list[ChatMessage]) -> list[ModelMessage]:
    """Frontend chat history -> pydantic-ai message history (user text is redacted again)."""
    return [
        ModelRequest(parts=[UserPromptPart(content=redact(m.content))])
        if m.role == "user"
        else ModelResponse(parts=[TextPart(content=m.content)])
        for m in messages
    ]

# Decides whether a question has anthing to do with 1177, before spedning any token.
def is_out_of_scope(messages: list[ChatMessage]) -> bool:
    """Skip the LLM when even the best chunk is far away from the question.
    The previous user question is included so follow ups like 'vad kostar det?' still find context.
    """
    user_texts = [m.content for m in messages if m.role == "user"][-2:]
    hits = search_chunks(" ".join(user_texts), k=1)
    return not hits or hits[0]["_distance"] > MAX_DISTANCE

# The main entry point.
async def chat(request: ChatRequest) -> ChatResponse:
    messages = request.messages[-HISTORY_TURNS:]
    question = messages[-1].content

    # 1. emergency -> answer directly, no LLM
    if is_emergency(question):
        logfire.info("emergency keyword detected")
        return emergency_response()

    # 2.nothing relevant in the knowledge base -> "vet inte", no LLM
    if is_out_of_scope(messages):   
        logfire.info("out of scope, best hit above distance threshold")
        return fallback_response()

    # 3. RAG agent, only redacted text reaches the LLM
    prompt = get_prompt("rag")
    with logfire.span("rag chat", prompt_version=prompt.version):
        result = await rag_agent.run(
            redact(question), message_history=to_model_messages(messages[:-1])
        )

    # 4. output check before the answer is shown or read aloud
    return redact_fields(result.output, ["answer"])
