"""Core domain types shared by the API, agent, tools and evals."""

from datetime import date, datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class BreakType(StrEnum):
    SSI_MISMATCH = "ssi_mismatch"
    ALLOCATION = "missing_or_wrong_allocation"
    PRICE_QUANTITY = "price_or_quantity_mismatch"
    UNMATCHED_CONFIRMATION = "unmatched_confirmation"
    CORPORATE_ACTION = "corporate_action_impact"
    INSUFFICIENT_SECURITIES = "insufficient_securities"
    UNKNOWN = "unknown"


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class BreakStatus(StrEnum):
    OPEN = "open"
    AWAITING_APPROVAL = "awaiting_approval"
    RESOLVED = "resolved"
    REJECTED = "rejected"
    ESCALATED = "escalated"


class TradeBreak(BaseModel):
    break_id: str
    trade_id: str
    counterparty_id: str
    description: str
    raised_at: datetime
    status: BreakStatus = BreakStatus.OPEN


class Trade(BaseModel):
    """A booked trade from trade capture (data/trades.csv).

    ``trade_type``: ``single``; ``block`` (a parent order to be split); or ``allocation`` (a child
    of a block, booked to one fund account). Allocations of a block should sum to its quantity.
    For bonds, ``quantity`` is face value and ``notional = quantity * price / 100``.
    """

    trade_id: str
    counterparty_id: str
    instrument: str
    asset_class: Literal["equity", "bond", "etf"]
    side: Literal["buy", "sell"]
    quantity: float
    price: float
    currency: str
    trade_date: date
    settlement_date: date
    trade_type: Literal["single", "block", "allocation"] = "single"
    parent_trade_id: str | None = None
    account_id: str | None = None
    instrument_name: str | None = None
    notional: float | None = None
    settlement_cycle: str | None = None
    trader_id: str | None = None
    book: str | None = None


class SSI(BaseModel):
    """Standing settlement instruction. Classified CONFIDENTIAL - account numbers must be masked
    before they leave the tool boundary (see sdc.guardrails.redaction)."""

    counterparty_id: str
    counterparty_name: str
    custodian: str
    bic: str
    account_number: str
    currency: str
    lei: str | None = None
    country: str | None = None
    effective_from: date | None = None
    last_changed_on: date | None = None  # SOP-001: escalate if changed in the last 5 business days
    classification: str = "CONFIDENTIAL"
    data_owner: str | None = None


class TriageResult(BaseModel):
    """Structured output of the triage call (increment 2.1)."""

    break_type: BreakType
    severity: Severity
    missing_fields: list[str] = Field(default_factory=list)
    next_step: str
    confidence: float = Field(ge=0.0, le=1.0)


class Citation(BaseModel):
    doc_id: str
    section: str
    snippet: str
    score: float = 0.0


class Draft(BaseModel):
    """What the LLM returns when asked to propose a resolution."""

    resolution: str
    draft_message: str


class Proposal(Draft):
    citations: list[Citation] = Field(default_factory=list)
    requires_approval: bool = True


class Decision(BaseModel):
    """Analyst decision at the human-approval interrupt (increment 2.8)."""

    action: Literal["approve", "edit", "reject"]
    reviewer: str = Field(min_length=1)
    edited_message: str | None = None
    comment: str | None = None
