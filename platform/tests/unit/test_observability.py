import json
import logging

from gap.common.config import Settings
from gap.observability.context import current_context, request_context
from gap.observability.logging import JsonFormatter, configure_logging


def render(record: logging.LogRecord) -> dict[str, object]:
    result: dict[str, object] = json.loads(JsonFormatter("svc").format(record))
    return result


def make_record(msg: str = "model call", **extra: object) -> logging.LogRecord:
    record = logging.LogRecord("gap.test", logging.INFO, __file__, 1, msg, None, None)
    record.__dict__.update(extra)
    return record


def test_log_carries_request_context_and_standard_fields() -> None:
    with request_context(trace_id="t-1", app="kb_assistant", tenant="acme"):
        entry = render(make_record(model="general", latency_ms=12.5, tokens_in=100))
    assert entry["trace_id"] == "t-1"
    assert entry["app"] == "kb_assistant"
    assert entry["model"] == "general"
    assert entry["latency_ms"] == 12.5


def test_non_whitelisted_fields_never_reach_logs() -> None:
    entry = render(make_record(prompt="user secret question", completion="answer"))
    assert "prompt" not in entry
    assert "completion" not in entry


def test_exception_type_is_logged() -> None:
    try:
        raise ValueError("boom")
    except ValueError:
        import sys

        record = make_record()
        record.exc_info = sys.exc_info()
    assert render(record)["error_type"] == "ValueError"


def test_nested_context_inherits_and_restores() -> None:
    with request_context(app="kb_assistant") as outer:
        with request_context(tenant="acme") as inner:
            assert inner.trace_id == outer.trace_id
            assert inner.app == "kb_assistant"
        assert current_context() == outer
    assert current_context() is None


def test_configure_logging_installs_json_handler() -> None:
    configure_logging(Settings(service_name="svc", log_json=True))
    assert isinstance(logging.getLogger().handlers[0].formatter, JsonFormatter)
