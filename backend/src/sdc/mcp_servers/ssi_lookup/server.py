"""Read-only MCP server for the SSI database (increment 2.7).

Run over stdio:  uv run sdc-mcp-ssi
"""

from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from sdc.mcp_servers.lookups import default_store, ssi_lookup

mcp = MCPServer("sdc-ssi-lookup")


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True))
def get_ssi(counterparty_id: str) -> dict[str, Any]:
    """Read-only. Look up the standing settlement instruction (SSI) we hold for a counterparty.

    Args:
        counterparty_id: Counterparty identifier in the form 'CP-<NAME>', e.g. 'CP-ALPHA'.

    Returns custodian, BIC, currency and a MASKED account number (last 4 digits only), or
    {"error": "not_found"} if the counterparty is unknown. Full account numbers are never returned.
    """
    return ssi_lookup(default_store(), counterparty_id) or {
        "error": "not_found",
        "counterparty_id": counterparty_id,
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
