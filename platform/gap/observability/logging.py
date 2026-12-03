"""Structured JSON logging with the platform's standard fields (plan §7.1).

Only whitelisted fields are emitted. Anything else passed via ``extra=`` is dropped, so
prompts, completions and other raw content cannot leak into logs by accident; that text
belongs in Langfuse, behind access control.
"""

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any, Final

from gap.common.config import Settings
from gap.observability.context import current_context

STANDARD_FIELDS: Final = (
    "span_id",
    "node",
    "model",
    "prompt_version",
    "latency_ms",
    "tokens_in",
    "tokens_out",
    "cost",
    "error_type",
    "fallback_reason",
    "tool",
    "risk_level",
)


class JsonFormatter(logging.Formatter):
    def __init__(self, service: str) -> None:
        super().__init__()
        self._service = service

    def format(self, record: logging.LogRecord) -> str:
        entry: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "service": self._service,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        ctx = current_context()
        if ctx is not None:
            entry["trace_id"] = ctx.trace_id
            for key in ("app", "tenant", "user_hash"):
                if (value := getattr(ctx, key)) is not None:
                    entry[key] = value
        for key in STANDARD_FIELDS:
            if (value := record.__dict__.get(key)) is not None:
                entry[key] = value
        if record.exc_info and record.exc_info[0] is not None:
            entry["error_type"] = entry.get("error_type") or record.exc_info[0].__name__
            entry["exc"] = self.formatException(record.exc_info)
        return json.dumps(entry, ensure_ascii=False, default=str)


def configure_logging(settings: Settings) -> None:
    handler = logging.StreamHandler(sys.stdout)
    if settings.log_json:
        handler.setFormatter(JsonFormatter(settings.service_name))
    else:
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(settings.log_level)
