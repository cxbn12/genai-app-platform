"""Session state contract (plan §6.5). Production implementation: Redis hash + TTL."""

from datetime import UTC, datetime
from typing import Literal, Protocol, runtime_checkable

from pydantic import BaseModel, Field


class Turn(BaseModel):
    role: Literal["user", "assistant"]
    content: str
    at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class SessionState(BaseModel):
    session_id: str
    turns: list[Turn] = []  # most recent N turns verbatim
    summary: str | None = None  # rolling summary of older turns

    def recent(self, n: int) -> list[Turn]:
        return self.turns[-n:] if n > 0 else []


@runtime_checkable
class SessionStore(Protocol):
    async def load(self, session_id: str) -> SessionState | None: ...

    async def save(self, state: SessionState, ttl_seconds: int) -> None: ...
