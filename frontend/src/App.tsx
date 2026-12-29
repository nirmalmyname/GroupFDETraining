import { useCallback, useEffect, useState } from "react";
import { api } from "./api/client";
import { BreakDetail } from "./components/BreakDetail";
import { BreakList } from "./components/BreakList";
import type { TradeBreak } from "./types";

export default function App() {
  const [breaks, setBreaks] = useState<TradeBreak[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(() => {
    api
      .listBreaks()
      .then((b) => {
        setBreaks(b);
        setError(null);
      })
      .catch((e: Error) => setError(`Could not load breaks: ${e.message}`));
  }, []);

  useEffect(refresh, [refresh]);

  const selected = breaks.find((b) => b.break_id === selectedId) ?? null;

  return (
    <div className="app">
      <header className="topbar">
        <h1>Settlement Desk Copilot</h1>
        <span className="muted">Northbridge Securities · Ops console</span>
      </header>
      {error && <p role="alert" className="error">{error}</p>}
      <main className="layout">
        <aside>
          <h2>Trade breaks</h2>
          <BreakList breaks={breaks} selectedId={selectedId} onSelect={setSelectedId} />
        </aside>
        <section>
          {selected ? (
            <BreakDetail brk={selected} onChanged={refresh} />
          ) : (
            <p className="muted">Select a break to triage it.</p>
          )}
        </section>
      </main>
    </div>
  );
}
