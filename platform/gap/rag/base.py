"""Retrieval contract (plan §6.3).

ACL filtering happens *inside* ``Retriever.retrieve`` using the caller's ``Principal``:
documents a user may not read must never reach the prompt.
"""

from typing import Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict, Field


class Principal(BaseModel):
    """The end user on whose behalf retrieval and tool calls run."""

    model_config = ConfigDict(frozen=True)

    user_id: str
    groups: frozenset[str] = frozenset()


class RetrievedChunk(BaseModel):
    model_config = ConfigDict(frozen=True)

    doc_id: str
    chunk_id: str
    text: str
    score: float
    source: str  # URI of the original document
    title: str | None = None

    @property
    def citation_id(self) -> str:
        """The id the model must cite: ``[doc_id#chunk_id]``."""
        return f"{self.doc_id}#{self.chunk_id}"


class RetrievalQuery(BaseModel):
    text: str = Field(min_length=1)
    top_k: int = Field(default=8, ge=1, le=100)
    filters: dict[str, str] = {}


@runtime_checkable
class Retriever(Protocol):
    async def retrieve(
        self, query: RetrievalQuery, principal: Principal
    ) -> list[RetrievedChunk]: ...
