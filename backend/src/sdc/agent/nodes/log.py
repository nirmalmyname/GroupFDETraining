from sdc.agent.deps import AgentDeps, audit
from sdc.agent.state import AgentState
from sdc.observability.logging import log_event


def log_decision(state: AgentState, deps: AgentDeps) -> AgentState:
    """Final node: write the decision trail. TODO(sprint-4.3): attach to the Langfuse trace."""
    log_event(
        "break_closed",
        break_id=state["break_id"],
        status=state.get("status"),
        outcome=state.get("outcome"),
        steps=[a["step"] for a in state.get("audit", [])],
    )
    return {"audit": [audit("log")]}
