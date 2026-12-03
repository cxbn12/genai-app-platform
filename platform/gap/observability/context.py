"""Request-scoped context (trace_id, app, tenant) propagated through async code.

Every log line and span reads from here, so a trace_id assigned at the API edge reaches
retrieval, model and tool calls without being passed by hand (plan §7).
"""

import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, replace


@dataclass(frozen=True, slots=True)
class RequestContext:
    trace_id: str
    app: str | None = None
    tenant: str | None = None
    user_hash: str | None = None  # never the raw user id: logs must not carry PII


_current: ContextVar[RequestContext | None] = ContextVar("gap_request_context", default=None)


def new_trace_id() -> str:
    return uuid.uuid4().hex


def current_context() -> RequestContext | None:
    return _current.get()


@contextmanager
def request_context(
    *,
    trace_id: str | None = None,
    app: str | None = None,
    tenant: str | None = None,
    user_hash: str | None = None,
) -> Iterator[RequestContext]:
    """Bind a request context; nested calls inherit unset fields from the outer one."""
    outer = _current.get()
    base = outer or RequestContext(trace_id=trace_id or new_trace_id())
    ctx = replace(
        base,
        trace_id=trace_id or base.trace_id,
        app=app or base.app,
        tenant=tenant or base.tenant,
        user_hash=user_hash or base.user_hash,
    )
    token = _current.set(ctx)
    try:
        yield ctx
    finally:
        _current.reset(token)
