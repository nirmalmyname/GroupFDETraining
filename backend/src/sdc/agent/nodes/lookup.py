from sdc.agent.deps import AgentDeps, audit
from sdc.agent.state import AgentState
from sdc.domain.models import BreakType

# Which break types need an SSI lookup. TODO(sprint-2.2): let the model choose tools instead and
# measure "picks get_trade / get_ssi correctly in >= 8 of 10 cases".
_NEEDS_SSI = {BreakType.SSI_MISMATCH, BreakType.UNMATCHED_CONFIRMATION}


def lookup(state: AgentState, deps: AgentDeps) -> AgentState:
    brk = state["brk"]
    trade = deps.tools.get_trade(brk["trade_id"])
    ssi = None
    tools_called = ["get_trade"]
    if BreakType(state["triage"]["break_type"]) in _NEEDS_SSI:
        ssi = deps.tools.get_ssi(brk["counterparty_id"])
        tools_called.append("get_ssi")
    return {
        "trade": trade,
        "ssi": ssi,
        "audit": [audit("lookup", tools=tools_called, trade_found=trade is not None)],
    }
