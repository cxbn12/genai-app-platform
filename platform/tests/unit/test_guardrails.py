import pytest
from pydantic import BaseModel

from gap.common.errors import SchemaViolationError
from gap.guardrails.output import extract_citations, parse_structured, unsupported_citations
from gap.rag.base import RetrievedChunk


class Answer(BaseModel):
    answer: str
    confidence: float


def chunk(doc: str, chunk_id: str) -> RetrievedChunk:
    return RetrievedChunk(doc_id=doc, chunk_id=chunk_id, text="t", score=1.0, source=f"kb://{doc}")


class TestParseStructured:
    def test_parses_plain_json(self) -> None:
        assert parse_structured('{"answer": "yes", "confidence": 0.9}', Answer).answer == "yes"

    def test_strips_markdown_fence(self) -> None:
        raw = '```json\n{"answer": "ok", "confidence": 1}\n```'
        assert parse_structured(raw, Answer).confidence == 1.0

    @pytest.mark.parametrize("raw", ["not json", '{"answer": "missing confidence"}', "[]"])
    def test_invalid_output_raises_retryable_schema_error(self, raw: str) -> None:
        with pytest.raises(SchemaViolationError) as exc_info:
            parse_structured(raw, Answer)
        assert exc_info.value.retryable


class TestCitations:
    def test_extracts_in_order_without_duplicates(self) -> None:
        text = "A [doc1#c2] then B [doc2#c1] and again [doc1#c2]. Not a citation: [note]."
        assert extract_citations(text) == ["doc1#c2", "doc2#c1"]

    def test_flags_citations_not_in_this_requests_retrieval(self) -> None:
        retrieved = [chunk("doc1", "c2")]
        assert unsupported_citations(["doc1#c2", "doc9#c1"], retrieved) == ["doc9#c1"]
