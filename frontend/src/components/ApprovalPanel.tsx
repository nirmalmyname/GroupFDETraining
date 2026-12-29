import { useState } from "react";
import type { Decision } from "../types";

interface Props {
  draftMessage: string;
  onDecide: (decision: Decision) => Promise<void> | void;
}

/** Four-eyes gate: nothing goes to a counterparty until a named analyst approves it. */
export function ApprovalPanel({ draftMessage, onDecide }: Props) {
  const [reviewer, setReviewer] = useState("");
  const [message, setMessage] = useState(draftMessage);
  const [comment, setComment] = useState("");
  const [busy, setBusy] = useState(false);

  const edited = message.trim() !== draftMessage.trim();
  const canSubmit = reviewer.trim().length > 0 && !busy;

  async function submit(action: Decision["action"]) {
    setBusy(true);
    try {
      await onDecide({
        action,
        reviewer: reviewer.trim(),
        edited_message: action === "edit" ? message : undefined,
        comment: comment.trim() || undefined,
      });
    } finally {
      setBusy(false);
    }
  }

  return (
    <section aria-label="Approval" className="panel approval">
      <h3>Human approval</h3>
      <label>
        Draft message to counterparty
        <textarea rows={6} value={message} onChange={(e) => setMessage(e.target.value)} />
      </label>
      <label>
        Reviewer
        <input value={reviewer} onChange={(e) => setReviewer(e.target.value)} placeholder="your name" />
      </label>
      <label>
        Comment (optional)
        <input value={comment} onChange={(e) => setComment(e.target.value)} />
      </label>
      <div className="actions">
        <button disabled={!canSubmit} onClick={() => submit(edited ? "edit" : "approve")}>
          {edited ? "Approve with edits" : "Approve"}
        </button>
        <button disabled={!canSubmit} className="danger" onClick={() => submit("reject")}>
          Reject
        </button>
      </div>
    </section>
  );
}
