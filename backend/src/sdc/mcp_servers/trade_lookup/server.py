"""Read-only MCP server for the trade capture system (increment 2.7).

Run over stdio:  uv run sdc-mcp-trade
"""

from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from sdc.mcp_servers.lookups import default_store, trade_lookup

mcp = MCPServer("sdc-trade-lookup")


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_trade(trade_id: str) -> dict[str, Any]:
    """Read-only. Look up one booked trade in the trade capture system.

    Args:
        trade_id: Trade identifier in the form 'TRD-<digits>', e.g. 'TRD-10001'.

    Returns the booked trade (counterparty, instrument, side, quantity, price, currency,
    trade and settlement dates), or {"error": "not_found"} if the id is unknown.
    """
    return trade_lookup(default_store(), trade_id) or {"error": "not_found", "trade_id": trade_id}


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
