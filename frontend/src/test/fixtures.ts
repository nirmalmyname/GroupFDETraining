import type { RunView, TradeBreak } from "../types";

export const breakFixture: TradeBreak = {
  break_id: "BRK-0001",
  trade_id: "TRD-10001",
  counterparty_id: "CP-ALPHA",
  description: "Counterparty SSI differs from our record.",
  raised_at: "2026-12-28T09:15:00Z",
  status: "open",
};

export const awaitingRun: RunView = {
  break_id: "BRK-0001",
  thread_id: "BRK-0001:abc",
  status: "awaiting_approval",
  triage: {
    break_type: "ssi_mismatch",
    severity: "high",
    missing_fields: [],
    next_step: "Check SSI",
    confidence: 0.85,
  },
  proposal: {
    resolution: "Ask counterparty to amend SSI.",
    draft_message: "Dear colleague, please amend your SSI.",
    citations: [{ doc_id: "SOP-001", section: "2. Steps", snippet: "...", score: 0.5 }],
    requires_approval: true,
  },
  outcome: null,
  audit: [],
};
