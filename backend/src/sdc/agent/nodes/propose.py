import json

from sdc.agent.deps import AgentDeps, audit
from sdc.agent.prompts import DRAFT_SYSTEM, PROMPT_VERSION
from sdc.agent.state import AgentState
from sdc.domain.models import BreakStatus, Citation, Draft, Proposal
from sdc.guardrails.redaction import redact_text
from sdc.llm.structured import structured_call


def propose(state: AgentState, deps: AgentDeps) -> AgentState:
    """Propose a resolution and draft the counterparty message (never sent without approval)."""
    context = {
        "break": state["brk"],
        "triage": state["triage"],
        "trade": state.get("trade"),
        "ssi": state.get("ssi"),
        "sop_excerpts": state.get("citations", []),
    }
    user = f"<context>{json.dumps(context, default=str)}</context>"
    draft, usage = structured_call(deps.llm, DRAFT_SYSTEM, user, Draft, step="propose")
    proposal = Proposal(
        resolution=draft.resolution,
        draft_message=redact_text(draft.draft_message),  # backstop; Bedrock Guardrails in 3.7
        citations=[Citation(**c) for c in state.get("citations", [])],
        requires_approval=True,
    )
    return {
        "proposal": proposal.model_dump(mode="json"),
        "status": BreakStatus.AWAITING_APPROVAL.value,
        "audit": [
            audit(
                "propose",
                prompt_version=PROMPT_VERSION,
                input_tokens=usage.input_tokens,
                output_tokens=usage.output_tokens,
            )
        ],
    }
