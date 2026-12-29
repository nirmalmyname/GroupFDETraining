"""Read-only lookup functions shared by the MCP servers and the local tool client.

Keeping the logic here means the MCP servers and the in-process client return identical data,
so moving the agent from local tools (2.2) to MCP (2.7) does not change behaviour.
"""

from functools import lru_cache
from typing import Any

from sdc.config import get_settings
from sdc.domain.repository import DataStore
from sdc.guardrails.redaction import mask_account


@lru_cache
def default_store() -> DataStore:
    return DataStore(get_settings().data_dir)


def trade_lookup(store: DataStore, trade_id: str) -> dict[str, Any] | None:
    trade = store.get_trade(trade_id)
    return trade.model_dump(mode="json") if trade else None


def ssi_lookup(store: DataStore, counterparty_id: str) -> dict[str, Any] | None:
    """SSI is CONFIDENTIAL: the account number is masked before it leaves the tool boundary."""
    ssi = store.get_ssi(counterparty_id)
    if ssi is None:
        return None
    data = ssi.model_dump(mode="json")
    data["account_number"] = mask_account(ssi.account_number)
    return data
