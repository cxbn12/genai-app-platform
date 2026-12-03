"""LLM gateway contract (plan §6.1).

Business code calls *logical* model names and never a vendor SDK, so models can be
swapped, routed by data classification and degraded without touching application code.
"""

from enum import StrEnum
from typing import Literal, Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict, Field

from gap.common.types import DataClassification


class LogicalModel(StrEnum):
    REASONING_LARGE = "reasoning-large"  # complex reasoning, high-risk review
    GENERAL = "general"  # routine generation
    FAST = "fast"  # classification / routing / extraction
    PRIVATE_CHAT = "private-chat"  # self-hosted (vLLM) for sensitive data


class ChatMessage(BaseModel):
    model_config = ConfigDict(frozen=True)

    role: Literal["system", "user", "assistant", "tool"]
    content: str


class ChatRequest(BaseModel):
    model: LogicalModel
    messages: list[ChatMessage] = Field(min_length=1)
    data_classification: DataClassification = DataClassification.INTERNAL
    prompt_version: str | None = None  # e.g. "kb-answer@1.3.0", logged and traced
    max_tokens: int = Field(default=1024, gt=0)
    temperature: float = Field(default=0.0, ge=0.0, le=2.0)
    response_schema: dict[str, object] | None = None  # JSON Schema for structured output


class TokenUsage(BaseModel):
    input_tokens: int = Field(default=0, ge=0)
    output_tokens: int = Field(default=0, ge=0)
    cost_usd: float = Field(default=0.0, ge=0.0)


class ChatResponse(BaseModel):
    content: str
    resolved_model: str  # the concrete model that answered, e.g. "claude-sonnet-5-5"
    usage: TokenUsage = TokenUsage()
    latency_ms: float = Field(default=0.0, ge=0.0)
    fallback_reason: str | None = None  # set when the primary model was not used


@runtime_checkable
class LLMClient(Protocol):
    async def chat(self, request: ChatRequest) -> ChatResponse: ...
