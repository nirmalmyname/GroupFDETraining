import type { BreakStatus } from "../types";

const LABELS: Record<BreakStatus, string> = {
  open: "Open",
  awaiting_approval: "Awaiting approval",
  resolved: "Resolved",
  rejected: "Rejected",
  escalated: "Escalated",
};

export function StatusBadge({ status }: { status: BreakStatus }) {
  return <span className={`badge badge-${status}`}>{LABELS[status]}</span>;
}
