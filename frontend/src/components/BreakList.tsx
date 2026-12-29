import type { TradeBreak } from "../types";
import { StatusBadge } from "./StatusBadge";

interface Props {
  breaks: TradeBreak[];
  selectedId: string | null;
  onSelect: (breakId: string) => void;
}

export function BreakList({ breaks, selectedId, onSelect }: Props) {
  if (breaks.length === 0) return <p>No open breaks.</p>;
  return (
    <table className="break-list">
      <thead>
        <tr>
          <th>Break</th>
          <th>Trade</th>
          <th>Counterparty</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {breaks.map((b) => (
          <tr
            key={b.break_id}
            className={b.break_id === selectedId ? "selected" : undefined}
            onClick={() => onSelect(b.break_id)}
          >
            <td>
              <button className="link" onClick={() => onSelect(b.break_id)}>
                {b.break_id}
              </button>
            </td>
            <td>{b.trade_id}</td>
            <td>{b.counterparty_id}</td>
            <td>
              <StatusBadge status={b.status} />
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
