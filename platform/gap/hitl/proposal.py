"""Structured Proposal: the only way an agent can request a side effect (plan §6.4, §6.7).

``params_hash`` binds an approval to the exact parameters approved, so "approve A,
execute B" is impossible: the executor recomputes the hash before acting.
"""

import hashlib
import json
from typing import Any, Literal

from pydantic import BaseModel, Field

from gap.common.types import RiskLevel


class Check(BaseModel):
    id: str  # e.g. "CFG-004"
    name: str
    result: Literal["pass", "fail", "warn"]
    evidence: str  # fact from a tool result; checks without evidence are not accepted


class Proposal(BaseModel):
    proposal_id: str
    app: str
    agent_version: str
    prompt_version: str
    action: str  # e.g. "jira.transition_issue"
    target: dict[str, Any]
    params: dict[str, Any]
    checks: list[Check] = []
    risk_level: RiskLevel
    recommendation: Literal["approve", "reject", "escalate"]
    confidence: float = Field(ge=0.0, le=1.0)
    rollback_plan: str = Field(min_length=1)  # no rollback plan, no execution
    citations: list[str] = Field(min_length=1)

    def params_hash(self) -> str:
        canonical = json.dumps(
            {"action": self.action, "target": self.target, "params": self.params},
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            default=str,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
