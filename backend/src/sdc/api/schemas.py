from typing import Any

from pydantic import BaseModel

from sdc.domain.models import BreakStatus, Proposal, TriageResult


class HealthResponse(BaseModel):
    status: str
    version: str
    llm_provider: str


class RunView(BaseModel):
    """What the ops console needs to show for one agent run on one break."""

    break_id: str
    thread_id: str
    status: BreakStatus
    triage: TriageResult | None = None
    proposal: Proposal | None = None
    outcome: str | None = None
    audit: list[dict[str, Any]] = []
