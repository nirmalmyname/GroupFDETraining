from sdc.agent.deps import AgentDeps, audit
from sdc.agent.state import AgentState


def extract(state: AgentState, deps: AgentDeps) -> AgentState:
    """Extract fields from confirmations / emails.

    TODO(sprint-2): use Textract or a Bedrock call to pull price, quantity, SSI etc. from the
    counterparty confirmation PDF in S3 and fill ``triage.missing_fields``. Pass-through for now.
    """
    return {"audit": [audit("extract", skipped=True)]}
