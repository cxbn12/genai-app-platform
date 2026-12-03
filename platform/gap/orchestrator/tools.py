"""Tool bus contract (plan §6.4).

Every tool declares its access type and risk. Agents may call ``read`` and ``propose``
tools directly; ``write`` tools are reachable only through an approved Proposal and the
deterministic executor (plan §4, principle 1).
"""

from enum import StrEnum
from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict, Field

from gap.common.errors import ToolNotPermittedError
from gap.common.types import RiskLevel
from gap.rag.base import Principal


class ToolAccess(StrEnum):
    READ = "read"
    PROPOSE = "propose"  # produces a Proposal, no side effects
    WRITE = "write"  # side effects: executor only


class ToolSpec(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str = Field(pattern=r"^[a-z][a-z0-9_.-]*$")
    description: str
    access: ToolAccess
    risk_level: RiskLevel
    required_scopes: frozenset[str] = frozenset()
    timeout_s: float = Field(default=10.0, gt=0)
    idempotent: bool = False  # only idempotent tools are retried automatically


class ToolResult(BaseModel):
    tool: str
    ok: bool
    content: Any = None
    error: str | None = None
    truncated: bool = False  # large results are cut before entering model context


def ensure_agent_callable(spec: ToolSpec, allow_list: frozenset[str]) -> None:
    """Raise unless an agent may invoke this tool directly."""
    if spec.name not in allow_list:
        raise ToolNotPermittedError(f"tool '{spec.name}' is not in the agent's allow-list")
    if spec.access is ToolAccess.WRITE:
        raise ToolNotPermittedError(
            f"tool '{spec.name}' has side effects; submit a Proposal instead of calling it"
        )


@runtime_checkable
class ToolBus(Protocol):
    def list_tools(self) -> list[ToolSpec]: ...

    async def call(self, name: str, args: dict[str, Any], principal: Principal) -> ToolResult: ...
