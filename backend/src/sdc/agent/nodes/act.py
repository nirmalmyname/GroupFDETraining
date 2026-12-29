from sdc.agent.deps import AgentDeps, audit
from sdc.agent.state import AgentState
from sdc.domain.models import BreakStatus, BreakType
from sdc.guardrails.redaction import redact_text


def act(state: AgentState, deps: AgentDeps) -> AgentState:
    """Carry out the APPROVED action. Only reachable through the approval gate.

    TODO(sprint-3.4): for fixes that must reach Settlement Core, append to the end-of-day batch
    file (sdc.integrations.settlement_batch) instead of writing anywhere directly.
    """
    decision = state["decision"]
    message = decision.get("edited_message") or state["proposal"]["draft_message"]
    deps.outbox.append(
        {
            "break_id": state["break_id"],
            "to": state["brk"]["counterparty_id"],
            "message": redact_text(message),
            "approved_by": decision["reviewer"],
        }
    )
    return {
        "status": BreakStatus.RESOLVED.value,
        "outcome": f"Message queued to {state['brk']['counterparty_id']} (simulated)",
        "audit": [audit("act", channel="outbox", edited=decision["action"] == "edit")],
    }


def escalate(state: AgentState, deps: AgentDeps) -> AgentState:
    """Low confidence, unknown type or no SOP found: hand to a senior analyst, do nothing else."""
    return {
        "status": BreakStatus.ESCALATED.value,
        "outcome": "Escalated to senior analyst",
        "audit": [audit("escalate", reason=_reason(state, deps))],
    }


def _reason(state: AgentState, deps: AgentDeps) -> str:
    triage = state["triage"]
    if triage["break_type"] == BreakType.UNKNOWN:
        return "unknown_break_type"
    if triage["confidence"] < deps.settings.min_confidence:
        return "low_confidence"
    return "no_sop_found"


def route_after_lookup(state: AgentState, deps: AgentDeps) -> str:
    triage = state["triage"]
    if (
        triage["break_type"] == BreakType.UNKNOWN
        or triage["confidence"] < deps.settings.min_confidence
        or not state.get("citations")
    ):
        return "escalate"
    return "propose"
