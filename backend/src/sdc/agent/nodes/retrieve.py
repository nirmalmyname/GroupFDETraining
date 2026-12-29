from sdc.agent.deps import AgentDeps, audit
from sdc.agent.state import AgentState


def retrieve_sop(state: AgentState, deps: AgentDeps) -> AgentState:
    """Ground the proposal in SOPs, with document + section citations (increment 2.3)."""
    query = f"{state['triage']['break_type'].replace('_', ' ')} {state['brk']['description']}"
    citations = deps.retriever.retrieve(query, k=3)
    return {
        "citations": [c.model_dump() for c in citations],
        "audit": [
            audit(
                "retrieve_sop",
                hits=[f"{c.doc_id}#{c.section}" for c in citations],
                empty=not citations,  # failure mode from 2.9: empty retrieval -> escalate
            )
        ],
    }
