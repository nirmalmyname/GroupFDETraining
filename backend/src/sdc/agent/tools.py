"""How the agent reaches trade and SSI data.

Sprint 2.2: ``LocalToolClient`` calls the lookups in-process.
TODO(sprint-2.7): add ``MCPToolClient`` that talks to sdc.mcp_servers over MCP (stdio or HTTP)
and make it the default, so the agent never imports the data layer directly.
"""

from typing import Any, Protocol

from sdc.domain.repository import DataStore
from sdc.mcp_servers.lookups import ssi_lookup, trade_lookup


class ToolClient(Protocol):
    def get_trade(self, trade_id: str) -> dict[str, Any] | None: ...
    def get_ssi(self, counterparty_id: str) -> dict[str, Any] | None: ...


class LocalToolClient:
    def __init__(self, store: DataStore) -> None:
        self._store = store

    def get_trade(self, trade_id: str) -> dict[str, Any] | None:
        return trade_lookup(self._store, trade_id)

    def get_ssi(self, counterparty_id: str) -> dict[str, Any] | None:
        return ssi_lookup(self._store, counterparty_id)
