"""The fakes must satisfy the platform contracts, and the contracts must enforce policy."""

import asyncio

import pytest

from gap.common.errors import DataRoutingError, ModelTimeoutError, ToolNotPermittedError
from gap.common.types import DataClassification, RiskLevel
from gap.gateway.base import ChatMessage, ChatRequest, LLMClient, LogicalModel
from gap.hitl.proposal import Proposal
from gap.memory.base import SessionState, SessionStore, Turn
from gap.orchestrator.harness import Harness, RunContext, RunResult, Task
from gap.orchestrator.tools import ToolAccess, ToolBus, ToolSpec, ensure_agent_callable
from gap.rag.base import Principal, RetrievalQuery, RetrievedChunk, Retriever
from gap.testing.fakes import FakeLLM, FakeToolBus, InMemorySessionStore, StaticRetriever

ALICE = Principal(user_id="alice", groups=frozenset({"finance"}))
BOB = Principal(user_id="bob", groups=frozenset({"eng"}))


def request(model: LogicalModel, cls: DataClassification) -> ChatRequest:
    return ChatRequest(
        model=model, messages=[ChatMessage(role="user", content="hi")], data_classification=cls
    )


def spec(name: str, access: ToolAccess) -> ToolSpec:
    return ToolSpec(name=name, description=name, access=access, risk_level=RiskLevel.L0)


def test_fakes_satisfy_protocols() -> None:
    assert isinstance(FakeLLM([]), LLMClient)
    assert isinstance(StaticRetriever([]), Retriever)
    assert isinstance(InMemorySessionStore(), SessionStore)
    assert isinstance(FakeToolBus({}), ToolBus)


class TestGatewayContract:
    def test_confidential_data_cannot_reach_hosted_models(self) -> None:
        llm = FakeLLM(["never"])
        with pytest.raises(DataRoutingError):
            asyncio.run(llm.chat(request(LogicalModel.GENERAL, DataClassification.CONFIDENTIAL)))

    def test_confidential_data_may_use_private_model(self) -> None:
        llm = FakeLLM(["ok"])
        resp = asyncio.run(
            llm.chat(request(LogicalModel.PRIVATE_CHAT, DataClassification.RESTRICTED))
        )
        assert resp.content == "ok"

    def test_scripted_errors_are_raised(self) -> None:
        llm = FakeLLM([ModelTimeoutError("slow")])
        with pytest.raises(ModelTimeoutError):
            asyncio.run(llm.chat(request(LogicalModel.FAST, DataClassification.PUBLIC)))


def test_retriever_filters_by_acl_before_returning() -> None:
    chunks = [
        RetrievedChunk(
            doc_id="pay", chunk_id="1", text="salary bands", score=0.9, source="kb://pay"
        ),
        RetrievedChunk(doc_id="faq", chunk_id="1", text="salary day", score=0.5, source="kb://faq"),
    ]
    retriever = StaticRetriever(chunks, acl={"pay": {"finance"}})
    query = RetrievalQuery(text="salary")
    assert [c.doc_id for c in asyncio.run(retriever.retrieve(query, ALICE))] == ["pay", "faq"]
    assert [c.doc_id for c in asyncio.run(retriever.retrieve(query, BOB))] == ["faq"]


def test_session_store_round_trip_is_isolated_copy() -> None:
    store = InMemorySessionStore()
    state = SessionState(session_id="s1", turns=[Turn(role="user", content="hello")])
    asyncio.run(store.save(state, ttl_seconds=60))
    state.turns.append(Turn(role="assistant", content="mutated after save"))
    loaded = asyncio.run(store.load("s1"))
    assert loaded is not None
    assert len(loaded.turns) == 1
    assert loaded.recent(5)[0].content == "hello"


class TestToolPolicy:
    def test_agent_may_call_read_and_propose_tools(self) -> None:
        allow = frozenset({"jira.get_issue", "jira.propose_transition"})
        ensure_agent_callable(spec("jira.get_issue", ToolAccess.READ), allow)
        ensure_agent_callable(spec("jira.propose_transition", ToolAccess.PROPOSE), allow)

    def test_write_tools_are_never_called_directly(self) -> None:
        tool = spec("jira.transition_issue", ToolAccess.WRITE)
        with pytest.raises(ToolNotPermittedError, match="Proposal"):
            ensure_agent_callable(tool, frozenset({tool.name}))

    def test_tools_outside_allow_list_are_rejected(self) -> None:
        with pytest.raises(ToolNotPermittedError, match="allow-list"):
            ensure_agent_callable(spec("sql.query", ToolAccess.READ), frozenset())

    def test_tool_bus_records_calls_and_reports_unknown_tools(self) -> None:
        bus = FakeToolBus({"echo": (spec("echo", ToolAccess.READ), lambda a: a["x"])})
        assert asyncio.run(bus.call("echo", {"x": 1}, ALICE)).content == 1
        assert not asyncio.run(bus.call("nope", {}, ALICE)).ok
        assert [c[0] for c in bus.calls] == ["echo", "nope"]


class EchoHarness:
    """Smallest agent satisfying the Harness contract: retrieve, then answer with citations."""

    def __init__(self, llm: LLMClient, retriever: Retriever) -> None:
        self._llm, self._retriever = llm, retriever

    async def run(self, task: Task, context: RunContext) -> RunResult | Proposal:
        chunks = await self._retriever.retrieve(
            RetrievalQuery(text=str(task.input["question"])), context.principal
        )
        reply = await self._llm.chat(request(LogicalModel.GENERAL, task.data_classification))
        return RunResult(
            output=reply.content, citations=[c.citation_id for c in chunks], usage=reply.usage
        )


def test_harness_contract_end_to_end_with_fakes() -> None:
    chunks = [
        RetrievedChunk(doc_id="faq", chunk_id="3", text="vpn setup", score=1, source="kb://faq")
    ]
    harness = EchoHarness(FakeLLM(["Use the VPN client [faq#3]"]), StaticRetriever(chunks))
    assert isinstance(harness, Harness)
    task = Task(task_id="t1", app="kb_assistant", input={"question": "vpn"})
    result = asyncio.run(harness.run(task, RunContext(principal=ALICE)))
    assert isinstance(result, RunResult)
    assert result.citations == ["faq#3"]
    assert result.usage.input_tokens == 10
