import asyncio

from sdc.mcp_servers.ssi_lookup.server import get_ssi
from sdc.mcp_servers.ssi_lookup.server import mcp as ssi_server
from sdc.mcp_servers.trade_lookup.server import get_trade
from sdc.mcp_servers.trade_lookup.server import mcp as trade_server


def test_get_trade_found_and_not_found():
    assert get_trade("TRD-10001")["counterparty_id"] == "CP-ALPHA"
    assert get_trade("TRD-404") == {"error": "not_found", "trade_id": "TRD-404"}


def test_get_ssi_never_returns_full_account_number():
    ssi = get_ssi("CP-ALPHA")
    assert ssi["account_number"] == "****2222"
    assert "11112222" not in str(ssi)


def test_servers_expose_one_read_only_tool_each():
    for server, name in ((trade_server, "get_trade"), (ssi_server, "get_ssi")):
        tools = asyncio.run(server.list_tools())
        assert [t.name for t in tools] == [name]
        assert tools[0].annotations.read_only_hint is True
        assert tools[0].description  # precise descriptions matter for tool choice (2.7)
