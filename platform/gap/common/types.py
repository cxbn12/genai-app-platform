"""Cross-cutting enums shared by every platform layer."""

from enum import IntEnum, StrEnum


class DataClassification(StrEnum):
    """Sensitivity of the data a request carries; drives model routing (plan §6.1)."""

    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"

    @property
    def allows_hosted_models(self) -> bool:
        """Confidential and above may only reach self-hosted or zero-data-retention models."""
        return self in (DataClassification.PUBLIC, DataClassification.INTERNAL)


class RiskLevel(IntEnum):
    """Risk of an action's side effects (plan §6.7). Ordered, so max() picks the riskiest."""

    L0 = 0  # read-only, no side effects -> automatic
    L1 = 1  # low risk, automatically reversible -> automatic + spot checks
    L2 = 2  # medium risk -> single approver
    L3 = 3  # high risk -> AI pre-review only, a human executes

    @property
    def requires_approval(self) -> bool:
        return self >= RiskLevel.L2

    @property
    def automatable(self) -> bool:
        """Whether the platform's executor may ever carry the action out itself."""
        return self <= RiskLevel.L2
