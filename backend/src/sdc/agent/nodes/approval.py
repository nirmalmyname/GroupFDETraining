from langgraph.types import interrupt

from sdc.agent.deps import AgentDeps, audit
from sdc.agent.state import AgentState
from sdc.domain.models import BreakStatus, Decision


def approve(state: AgentState, deps: AgentDeps) -> AgentState:
    """Human approval gate (increment 2.8). The graph PAUSES here until an analyst decides.

    Resume with ``graph.invoke(Command(resume=Decision(...).model_dump()), config)``.
    Note: LangGraph re-runs this node from the top on resume, so keep it side-effect free
    before the ``interrupt`` call.
    """
    raw = interrupt({"break_id": state["break_id"], "proposal": state["proposal"]})
    decision = Decision.model_validate(raw)
    update: AgentState = {
        "decision": decision.model_dump(mode="json"),
        "audit": [audit("approve", action=decision.action, reviewer=decision.reviewer)],
    }
    if decision.action == "reject":
        update["status"] = BreakStatus.REJECTED.value
        update["outcome"] = f"Rejected by {decision.reviewer}"
    return update


def route_after_approval(state: AgentState) -> str:
    return "log" if state["decision"]["action"] == "reject" else "act"
