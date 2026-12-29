from sdc.agent.deps import AgentDeps, audit
from sdc.agent.state import AgentState


def intake(state: AgentState, deps: AgentDeps) -> AgentState:
    """Load the break record. TODO(sprint-2): also accept a raw counterparty email as input."""
    brk = deps.store.get_break(state["break_id"])
    if brk is None:
        raise ValueError(f"Unknown break {state['break_id']}")
    return {"brk": brk.model_dump(mode="json"), "audit": [audit("intake")]}
