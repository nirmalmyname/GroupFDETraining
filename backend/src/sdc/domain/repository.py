"""Read-only access to the synthetic data pack in ``data/``.

These stand in for the trade capture system, the SSI database and the break queue. In Sprint 2
the trade and SSI lookups are reached through MCP servers (sdc.mcp_servers) rather than directly.
"""

import json
from pathlib import Path

from sdc.domain.models import SSI, BreakStatus, Trade, TradeBreak


def _load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


class DataStore:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self._trades = {t["trade_id"]: Trade(**t) for t in _load(data_dir / "trades.json")}
        self._ssi = {s["counterparty_id"]: SSI(**s) for s in _load(data_dir / "ssi.json")}
        self._breaks = {b["break_id"]: TradeBreak(**b) for b in _load(data_dir / "breaks.json")}

    # --- trade capture (read-only) ---
    def get_trade(self, trade_id: str) -> Trade | None:
        return self._trades.get(trade_id)

    # --- SSI database (read-only) ---
    def get_ssi(self, counterparty_id: str) -> SSI | None:
        return self._ssi.get(counterparty_id)

    # --- break queue (status is in-memory for the skeleton) ---
    def list_breaks(self) -> list[TradeBreak]:
        return sorted(self._breaks.values(), key=lambda b: b.raised_at)

    def get_break(self, break_id: str) -> TradeBreak | None:
        return self._breaks.get(break_id)

    def set_status(self, break_id: str, status: BreakStatus) -> None:
        self._breaks[break_id].status = status
