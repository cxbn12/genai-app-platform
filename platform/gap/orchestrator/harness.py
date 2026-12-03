"""Harness Adapter contract (plan §6.2).

Every agent, whether a LangGraph graph or an exploratory Deep Agents / Claude Agent SDK
agent, exposes ``run(task, context)``. Governance and evaluation depend only on this
interface, so frameworks and models can be swapped without touching them.
"""

from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, Field

from gap.common.types import DataClassification
from gap.gateway.base import TokenUsage
from gap.hitl.proposal import Proposal
from gap.rag.base import Principal


class Task(BaseModel):
    task_id: str
    app: str
    input: dict[str, Any]
    data_classification: DataClassification = DataClassification.INTERNAL


class RunContext(BaseModel):
    principal: Principal
    session_id: str | None = None
    max_steps: int = Field(default=25, ge=1)
    token_budget: int = Field(default=50_000, ge=1)
    timeout_s: float = Field(default=60.0, gt=0)


class ToolCallRecord(BaseModel):
    tool: str
    ok: bool
    latency_ms: float


class RunResult(BaseModel):
    output: str | dict[str, Any]
    citations: list[str] = []
    usage: TokenUsage = TokenUsage()
    tool_calls: list[ToolCallRecord] = []
    degraded: bool = False  # true when any fallback was used


@runtime_checkable
class Harness(Protocol):
    async def run(self, task: Task, context: RunContext) -> RunResult | Proposal: ...
