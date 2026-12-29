import { useEffect, useState } from "react";
import { api } from "../api/client";
import type { Decision, RunView, TradeBreak } from "../types";
import { ApprovalPanel } from "./ApprovalPanel";
import { StatusBadge } from "./StatusBadge";

interface Props {
  brk: TradeBreak;
  onChanged: () => void;
}

export function BreakDetail({ brk, onChanged }: Props) {
  const [run, setRun] = useState<RunView | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    setRun(null);
    setError(null);
    api
      .getRun(brk.break_id)
      .then((r) => !cancelled && setRun(r))
      .catch((e: Error) => !cancelled && setError(e.message));
    return () => {
      cancelled = true;
    };
  }, [brk.break_id]);

  async function call(fn: () => Promise<RunView>) {
    setBusy(true);
    setError(null);
    try {
      setRun(await fn());
      onChanged();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  const status = run?.status ?? brk.status;
  const canTriage = status === "open" || status === "rejected" || status === "escalated";

  return (
    <article className="panel detail">
      <header>
        <h2>
          {brk.break_id} <StatusBadge status={status} />
        </h2>
        <p>{brk.description}</p>
        <p className="muted">
          Trade {brk.trade_id} · Counterparty {brk.counterparty_id}
        </p>
      </header>

      {canTriage && (
        <button disabled={busy} onClick={() => call(() => api.triage(brk.break_id))}>
          {busy ? "Running copilot…" : "Run copilot triage"}
        </button>
      )}
      {error && <p role="alert" className="error">{error}</p>}

      {run?.triage && (
        <section aria-label="Triage" className="panel">
          <h3>Triage</h3>
          <dl>
            <dt>Break type</dt>
            <dd>{run.triage.break_type}</dd>
            <dt>Severity</dt>
            <dd>{run.triage.severity}</dd>
            <dt>Confidence</dt>
            <dd>{Math.round(run.triage.confidence * 100)}%</dd>
            <dt>Next step</dt>
            <dd>{run.triage.next_step}</dd>
          </dl>
        </section>
      )}

      {run?.proposal && (
        <section aria-label="Proposal" className="panel">
          <h3>Proposed resolution</h3>
          <p>{run.proposal.resolution}</p>
          <h4>Sources</h4>
          <ul>
            {run.proposal.citations.map((c) => (
              <li key={`${c.doc_id}-${c.section}`}>
                <strong>{c.doc_id}</strong> § {c.section}
              </li>
            ))}
          </ul>
        </section>
      )}

      {run?.status === "awaiting_approval" && run.proposal && (
        <ApprovalPanel
          key={run.thread_id}
          draftMessage={run.proposal.draft_message}
          onDecide={(d: Decision) => call(() => api.decide(brk.break_id, d))}
        />
      )}

      {run?.outcome && <p className="outcome">Outcome: {run.outcome}</p>}
    </article>
  );
}
