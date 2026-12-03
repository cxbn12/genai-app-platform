"""Output guardrails (plan §6.8): structured-output parsing and citation verification."""

import json
import re
from collections.abc import Iterable

from pydantic import BaseModel, ValidationError

from gap.common.errors import SchemaViolationError
from gap.rag.base import RetrievedChunk

_FENCE = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.DOTALL)
_CITATION = re.compile(r"\[([^\[\]\s#]+#[^\[\]\s]+)\]")


def parse_structured[T: BaseModel](raw: str, model: type[T]) -> T:
    """Parse model output into ``model``; raise SchemaViolationError with a retry hint."""
    text = raw.strip()
    if match := _FENCE.match(text):
        text = match.group(1)
    try:
        return model.model_validate(json.loads(text))
    except (json.JSONDecodeError, ValidationError) as exc:
        raise SchemaViolationError(f"output does not match {model.__name__}: {exc}") from exc


def extract_citations(answer: str) -> list[str]:
    """Return citation ids written as ``[doc_id#chunk_id]``, in order, de-duplicated."""
    return list(dict.fromkeys(_CITATION.findall(answer)))


def unsupported_citations(cited: Iterable[str], retrieved: Iterable[RetrievedChunk]) -> list[str]:
    """Citations that do not point at a chunk retrieved for *this* request."""
    known = {chunk.citation_id for chunk in retrieved}
    return [c for c in cited if c not in known]
