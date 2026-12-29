"""Typed agent state. Values are JSON-friendly dicts so the checkpointer can persist them."""

import operator
from typing import Annotated, Any, TypedDict


class AgentState(TypedDict, total=False):
    break_id: str
    brk: dict[str, Any]  # TradeBreak
    triage: dict[str, Any]  # TriageResult
    citations: list[dict[str, Any]]  # list[Citation]
    trade: dict[str, Any] | None
    ssi: dict[str, Any] | None  # account number already masked
    proposal: dict[str, Any]  # Proposal
    decision: dict[str, Any]  # Decision
    status: str  # BreakStatus
    outcome: str
    audit: Annotated[list[dict[str, Any]], operator.add]  # append-only audit trail
