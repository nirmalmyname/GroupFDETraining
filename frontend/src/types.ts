// Mirrors the backend Pydantic models in backend/src/sdc/domain/models.py and api/schemas.py.
// TODO: generate these from the FastAPI OpenAPI schema (/openapi.json) once the API settles.

export type BreakStatus = "open" | "awaiting_approval" | "resolved" | "rejected" | "escalated";

export type BreakType =
  | "ssi_mismatch"
  | "missing_or_wrong_allocation"
  | "price_or_quantity_mismatch"
  | "unmatched_confirmation"
  | "corporate_action_impact"
  | "insufficient_securities"
  | "unknown";

export interface TradeBreak {
  break_id: string;
  trade_id: string;
  counterparty_id: string;
  description: string;
  raised_at: string;
  status: BreakStatus;
}

export interface TriageResult {
  break_type: BreakType;
  severity: "low" | "medium" | "high";
  missing_fields: string[];
  next_step: string;
  confidence: number;
}

export interface Citation {
  doc_id: string;
  section: string;
  snippet: string;
  score: number;
}

export interface Proposal {
  resolution: string;
  draft_message: string;
  citations: Citation[];
  requires_approval: boolean;
}

export interface RunView {
  break_id: string;
  thread_id: string;
  status: BreakStatus;
  triage: TriageResult | null;
  proposal: Proposal | null;
  outcome: string | null;
  audit: Array<Record<string, unknown> & { step: string }>;
}

export interface Decision {
  action: "approve" | "edit" | "reject";
  reviewer: string;
  edited_message?: string;
  comment?: string;
}
