"""The synthetic data pack must match the distributions the discovery and value docs rely on."""

import csv
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

import pytest

from sdc.config import REPO_ROOT
from sdc.datagen.generate import BREAK_SHARES, generate
from sdc.domain.repository import DataStore


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


@pytest.fixture(scope="module")
def pack(tmp_path_factory) -> dict[str, list[dict[str, str]]]:
    out = tmp_path_factory.mktemp("pack")
    paths = generate(out)
    return {name: _rows(p) for name, p in paths.items()} | {"_dir": out}


def test_sizes_match_the_brief(pack):
    assert len(pack["ssi"]) == 150
    assert len(pack["trades"]) == 5000
    assert len(pack["breaks"]) == 325  # 300 historical + 25 open


def test_break_type_shares_are_exact(pack):
    hist = [b for b in pack["breaks"] if b["status"] == "resolved"]
    counts = Counter(b["break_type"] for b in hist)
    assert counts == {k: round(300 * v) for k, v in BREAK_SHARES.items()}


def test_baseline_rates_match_discovery(pack):
    hist = [b for b in pack["breaks"] if b["status"] == "resolved"]
    esc = [b for b in hist if b["escalated"] == "Y"]
    assert len(esc) == 105  # 35%
    assert sum(b["escalated_to"] == "compliance" for b in esc) == 15  # 1 in 7
    assert sum(b["escalation_reason"] == "precautionary" for b in esc) == 35  # a third
    assert sum(b["open_after_t2"] == "Y" for b in hist) == 18  # 6%


def test_handling_time_means_match_the_baseline(pack):
    hist = [b for b in pack["breaks"] if b["status"] == "resolved"]
    elapsed = [
        (datetime.fromisoformat(b["closed_at"]) - datetime.fromisoformat(b["opened_at"])).seconds
        / 60
        for b in hist
    ]
    hands = [float(b["hands_on_minutes"]) for b in hist]
    assert sum(elapsed) / len(elapsed) == pytest.approx(22.0, abs=0.5)
    assert sum(hands) / len(hands) == pytest.approx(13.5, abs=0.1)
    assert all(h <= e for h, e in zip(hands, elapsed, strict=True))


def test_referential_integrity(pack):
    trades = {t["trade_id"]: t for t in pack["trades"]}
    cps = {s["counterparty_id"] for s in pack["ssi"]}
    assert all(t["counterparty_id"] in cps for t in trades.values())
    assert all(t["parent_trade_id"] in trades for t in trades.values() if t["parent_trade_id"])
    for b in pack["breaks"]:
        assert trades[b["trade_id"]]["counterparty_id"] == b["counterparty_id"]
    assert len({b["trade_id"] for b in pack["breaks"]}) == len(pack["breaks"])


def test_allocation_breaks_are_really_broken_and_healthy_blocks_are_not(pack):
    trades = pack["trades"]
    by_parent: dict[str, float] = Counter()
    for t in trades:
        if t["parent_trade_id"]:
            by_parent[t["parent_trade_id"]] += float(t["quantity"])
    alloc_breaks = {
        b["trade_id"] for b in pack["breaks"] if b["break_type"] == "missing_or_wrong_allocation"
    }
    for t in trades:
        if t["trade_type"] != "block":
            continue
        balanced = by_parent.get(t["trade_id"], 0) == float(t["quantity"])
        assert balanced != (t["trade_id"] in alloc_breaks), t["trade_id"]


def test_no_full_account_numbers_outside_the_ssi_file(pack):
    accounts = {s["account_number"] for s in pack["ssi"]}
    assert all(re.fullmatch(r"ACCT-\d{8}", a) for a in accounts)
    for b in pack["breaks"]:
        text = b["description"] + " " + b["resolution_note"]
        assert not any(a in text for a in accounts), b["break_id"]
        assert not re.search(r"\b\d{8,}\b", text), b["break_id"]


def test_trades_fall_on_business_days(pack):
    assert all(datetime.fromisoformat(t["trade_date"]).weekday() < 5 for t in pack["trades"])


def test_anchor_records_are_stable(pack):
    ssi = {s["counterparty_id"]: s for s in pack["ssi"]}
    assert ssi["CP-ALPHA"]["account_number"] == "ACCT-11112222"
    breaks = {b["break_id"]: b for b in pack["breaks"]}
    assert breaks["BRK-0001"]["trade_id"] == "TRD-10001"
    assert breaks["BRK-0001"]["status"] == "open"


def test_generation_is_deterministic_and_committed_files_are_current(pack):
    for name in ("ssi", "trades", "breaks"):
        generated = (pack["_dir"] / f"{name}.csv").read_text(encoding="utf-8")
        committed = (REPO_ROOT / "data" / f"{name}.csv").read_text(encoding="utf-8")
        assert generated == committed, f"data/{name}.csv is stale: run `uv run sdc-gen-data`"


def test_datastore_hides_labels_from_the_agent():
    store = DataStore(REPO_ROOT / "data")
    brk = store.get_break("BRK-0001")
    assert "break_type" not in brk.model_dump()
    assert store.get_ticket("BRK-0001")["break_type"] == "ssi_mismatch"
    assert store.list_breaks()[0].raised_at >= store.list_breaks()[-1].raised_at  # newest first
    assert {b.status for b in store.list_breaks(status="open")} == {"open"}
    assert len(store.get_allocations("TRD-10002")) == 0  # anchor block with missing allocation


def test_numbers_are_plain_decimals(pack):
    for t in pack["trades"]:
        for col in ("quantity", "price", "notional"):
            assert re.fullmatch(r"\d+(\.\d+)?", t[col]), (t["trade_id"], col, t[col])
