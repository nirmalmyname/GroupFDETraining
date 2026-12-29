from sdc.agent.deps import AgentDeps, audit
from sdc.agent.prompts import PROMPT_VERSION, TRIAGE_SYSTEM
from sdc.agent.state import AgentState
from sdc.domain.models import TriageResult
from sdc.llm.structured import structured_call


def classify(state: AgentState, deps: AgentDeps) -> AgentState:
    """Structured triage call (increment 2.1)."""
    brk = state["brk"]
    user = (
        f"Trade id: {brk['trade_id']}\nCounterparty: {brk['counterparty_id']}\n"
        f"<break>{brk['description']}</break>"
    )
    triage, usage = structured_call(deps.llm, TRIAGE_SYSTEM, user, TriageResult, step="classify")
    return {
        "triage": triage.model_dump(mode="json"),
        "audit": [
            audit(
                "classify",
                prompt_version=PROMPT_VERSION,
                break_type=triage.break_type.value,
                confidence=triage.confidence,
                input_tokens=usage.input_tokens,
                output_tokens=usage.output_tokens,
            )
        ],
    }
