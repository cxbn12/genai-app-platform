"""Risk scoring (plan §6.7): risk = max(rule verdict, impact score, LLM assessment).

The LLM can only *raise* risk. Low confidence escalates to human approval. Fail-closed:
a missing rule verdict is treated as the highest level, never as "no risk".
"""

from gap.common.types import RiskLevel

DEFAULT_CONFIDENCE_THRESHOLD = 0.8


def score_risk(
    *,
    rule_level: RiskLevel | None,
    impact_level: RiskLevel,
    llm_level: RiskLevel | None = None,
    llm_confidence: float | None = None,
    confidence_threshold: float = DEFAULT_CONFIDENCE_THRESHOLD,
) -> RiskLevel:
    if rule_level is None:  # policy engine unavailable or rule missing -> fail closed
        return RiskLevel.L3
    level = max(rule_level, impact_level, llm_level or RiskLevel.L0)
    if llm_confidence is not None and llm_confidence < confidence_threshold:
        level = max(level, RiskLevel.L2)
    return level
