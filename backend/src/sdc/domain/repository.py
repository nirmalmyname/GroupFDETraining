"""Read-only access to the synthetic data pack in ``data/`` (CSV files).

These stand in for the trade capture system, the SSI database and the break queue. In Sprint 2
the trade and SSI lookups are reached through MCP servers (sdc.mcp_servers) rather than directly.

``breaks.csv`` also holds **labels**: the true break type, outcome and escalation history. They are
the answers the copilot must work out, so they never go into ``TradeBreak`` (what the agent sees).
Evals read them through ``get_ticket``.
"""

import csv
from pathlib import Path
from typing import Any

from sdc.domain.models import SSI, BreakStatus, Trade, TradeBreak

# Columns of breaks.csv the agent may see. Everything else is a label or history.
_BREAK_FIELDS = ("break_id", "trade_id", "counterparty_id", "description", "raised_at", "status")


def _load(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8", newline="") as fh:
        # Empty CSV cells mean "not set".
        return [{k: (v if v != "" else None) for k, v in row.items()} for row in csv.DictReader(fh)]


class DataStore:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self._trades = {t["trade_id"]: Trade(**t) for t in _load(data_dir / "trades.csv")}
        self._ssi = {s["counterparty_id"]: SSI(**s) for s in _load(data_dir / "ssi.csv")}
        self._tickets = {b["break_id"]: b for b in _load(data_dir / "breaks.csv")}
        self._breaks = {
            bid: TradeBreak(**{k: row[k] for k in _BREAK_FIELDS})
            for bid, row in self._tickets.items()
        }

    # --- trade capture (read-only) ---
    def get_trade(self, trade_id: str) -> Trade | None:
        return self._trades.get(trade_id)

    def get_allocations(self, block_trade_id: str) -> list[Trade]:
        return [t for t in self._trades.values() if t.parent_trade_id == block_trade_id]

    # --- SSI database (read-only) ---
    def get_ssi(self, counterparty_id: str) -> SSI | None:
        return self._ssi.get(counterparty_id)

    # --- break queue (status is in-memory for the skeleton) ---
    def list_breaks(self, status: BreakStatus | None = None) -> list[TradeBreak]:
        """Newest first, optionally filtered by status."""
        breaks = [b for b in self._breaks.values() if status is None or b.status == status]
        return sorted(breaks, key=lambda b: (b.raised_at, b.break_id), reverse=True)

    def get_break(self, break_id: str) -> TradeBreak | None:
        return self._breaks.get(break_id)

    def set_status(self, break_id: str, status: BreakStatus) -> None:
        self._breaks[break_id].status = status

    # --- labels and history: for evals and baselines only, never for the agent ---
    def get_ticket(self, break_id: str) -> dict[str, Any] | None:
        return self._tickets.get(break_id)
