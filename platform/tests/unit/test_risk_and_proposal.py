import pytest
from pydantic import ValidationError

from gap.common.types import RiskLevel
from gap.hitl.proposal import Check, Proposal
from gap.hitl.risk import score_risk


def make_proposal(**overrides: object) -> Proposal:
    fields: dict[str, object] = {
        "proposal_id": "prp_0001",
        "app": "ops_assistant",
        "agent_version": "0.1.0",
        "prompt_version": "ops-triage@0.1.0",
        "action": "jira.transition_issue",
        "target": {"issue": "OPS-42"},
        "params": {"to": "In Progress", "assignee": "team-sre"},
        "checks": [
            Check(id="OPS-001", name="issue exists", result="pass", evidence="jira://OPS-42")
        ],
        "risk_level": RiskLevel.L2,
        "recommendation": "approve",
        "confidence": 0.9,
        "rollback_plan": "transition OPS-42 back to Open",
        "citations": ["jira://OPS-42"],
    }
    return Proposal.model_validate(fields | overrides)


class TestScoreRisk:
    def test_takes_the_highest_of_rule_impact_and_llm(self) -> None:
        assert (
            score_risk(rule_level=RiskLevel.L1, impact_level=RiskLevel.L0, llm_level=RiskLevel.L2)
            == RiskLevel.L2
        )

    def test_llm_cannot_lower_a_rule_verdict(self) -> None:
        assert (
            score_risk(rule_level=RiskLevel.L3, impact_level=RiskLevel.L0, llm_level=RiskLevel.L0)
            == RiskLevel.L3
        )

    def test_missing_rule_verdict_fails_closed(self) -> None:
        assert score_risk(rule_level=None, impact_level=RiskLevel.L0) == RiskLevel.L3

    def test_low_confidence_escalates_to_approval(self) -> None:
        level = score_risk(rule_level=RiskLevel.L0, impact_level=RiskLevel.L1, llm_confidence=0.5)
        assert level == RiskLevel.L2
        assert level.requires_approval

    def test_confident_low_risk_stays_automatic(self) -> None:
        level = score_risk(rule_level=RiskLevel.L0, impact_level=RiskLevel.L1, llm_confidence=0.95)
        assert level == RiskLevel.L1
        assert not level.requires_approval


def test_l3_is_never_automatable() -> None:
    assert not RiskLevel.L3.automatable
    assert RiskLevel.L2.automatable


class TestProposal:
    def test_params_hash_is_stable_across_key_order(self) -> None:
        a = make_proposal(params={"to": "Done", "assignee": "x"})
        b = make_proposal(params={"assignee": "x", "to": "Done"})
        assert a.params_hash() == b.params_hash()

    def test_params_hash_changes_when_parameters_change(self) -> None:
        assert make_proposal().params_hash() != make_proposal(params={"to": "Done"}).params_hash()

    def test_params_hash_ignores_narrative_fields(self) -> None:
        assert make_proposal().params_hash() == make_proposal(confidence=0.1).params_hash()

    @pytest.mark.parametrize(
        "overrides",
        [{"rollback_plan": ""}, {"citations": []}, {"confidence": 1.5}],
    )
    def test_rejects_unsafe_proposals(self, overrides: dict[str, object]) -> None:
        with pytest.raises(ValidationError):
            make_proposal(**overrides)
