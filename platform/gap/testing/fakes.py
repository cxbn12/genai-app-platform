"""In-memory fakes of the platform contracts, for unit and component tests.

They behave like the real implementations where tests depend on it (ACL filtering, TTL
semantics are ignored, data-classification routing is enforced) and record every call.
"""

from collections import deque
from collections.abc import Callable, Iterable
from typing import Any

from gap.common.errors import DataRoutingError, ToolError
from gap.gateway.base import ChatRequest, ChatResponse, LogicalModel, TokenUsage
from gap.memory.base import SessionState
from gap.orchestrator.tools import ToolResult, ToolSpec
from gap.rag.base import Principal, RetrievalQuery, RetrievedChunk


class FakeLLM:
    """Returns scripted replies in order; an Exception in the script is raised instead."""

    def __init__(self, script: Iterable[str | Exception], resolved_model: str = "fake-model"):
        self._script: deque[str | Exception] = deque(script)
        self._resolved_model = resolved_model
        self.requests: list[ChatRequest] = []

    async def chat(self, request: ChatRequest) -> ChatResponse:
        self.requests.append(request)
        if (
            not request.data_classification.allows_hosted_models
            and request.model is not LogicalModel.PRIVATE_CHAT
        ):
            raise DataRoutingError(
                f"{request.data_classification} data must use {LogicalModel.PRIVATE_CHAT}"
            )
        if not self._script:
            raise AssertionError("FakeLLM script exhausted")
        reply = self._script.popleft()
        if isinstance(reply, Exception):
            raise reply
        return ChatResponse(
            content=reply,
            resolved_model=self._resolved_model,
            usage=TokenUsage(input_tokens=10, output_tokens=len(reply.split())),
        )


class StaticRetriever:
    """Keyword retriever over fixed chunks with per-document ACLs (empty ACL = public)."""

    def __init__(self, chunks: Iterable[RetrievedChunk], acl: dict[str, set[str]] | None = None):
        self._chunks = list(chunks)
        self._acl = acl or {}
        self.queries: list[RetrievalQuery] = []

    async def retrieve(self, query: RetrievalQuery, principal: Principal) -> list[RetrievedChunk]:
        self.queries.append(query)
        terms = {t.lower() for t in query.text.split()}
        hits = [
            c
            for c in self._chunks
            if self._allowed(c.doc_id, principal) and terms & set(c.text.lower().split())
        ]
        return sorted(hits, key=lambda c: c.score, reverse=True)[: query.top_k]

    def _allowed(self, doc_id: str, principal: Principal) -> bool:
        groups = self._acl.get(doc_id)
        return not groups or bool(groups & principal.groups)


class InMemorySessionStore:
    def __init__(self) -> None:
        self._data: dict[str, SessionState] = {}

    async def load(self, session_id: str) -> SessionState | None:
        state = self._data.get(session_id)
        return state.model_copy(deep=True) if state else None

    async def save(self, state: SessionState, ttl_seconds: int) -> None:
        self._data[state.session_id] = state.model_copy(deep=True)


ToolHandler = Callable[[dict[str, Any]], Any]


class FakeToolBus:
    def __init__(self, tools: dict[str, tuple[ToolSpec, ToolHandler]]):
        self._tools = tools
        self.calls: list[tuple[str, dict[str, Any], Principal]] = []

    def list_tools(self) -> list[ToolSpec]:
        return [spec for spec, _ in self._tools.values()]

    async def call(self, name: str, args: dict[str, Any], principal: Principal) -> ToolResult:
        self.calls.append((name, args, principal))
        if name not in self._tools:
            return ToolResult(tool=name, ok=False, error="unknown tool")
        _, handler = self._tools[name]
        try:
            return ToolResult(tool=name, ok=True, content=handler(args))
        except ToolError as exc:
            return ToolResult(tool=name, ok=False, error=str(exc))
