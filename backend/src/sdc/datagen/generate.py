"""Synthetic data pack generator for the Settlement Desk Copilot.

Writes three CSV files into ``data/``:

* ``ssi.csv``    - 150 counterparties' standing settlement instructions (CONFIDENTIAL, synthetic)
* ``trades.csv`` - 5,000 booked trades from trade capture, including block trades and allocations
* ``breaks.csv`` - 300 historical break tickets (with outcomes) + 25 open breaks for today's queue

Run:  ``uv run sdc-gen-data``  (deterministic: the same seed always produces the same files)

Every distribution below comes from the project brief or the discovery / value docs, and is listed
in ``data/README.md``. All names, identifiers and account numbers are invented.
"""

from __future__ import annotations

import argparse
import csv
import math
import random
import string
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any

from sdc.config import REPO_ROOT

# --------------------------------------------------------------------------------------------
# Parameters (source in brackets: B = project brief, D = discovery notes, V = value docs, A = ours)
# --------------------------------------------------------------------------------------------
SEED = 20261231
IST = timezone(timedelta(hours=5, minutes=30))
EXTRACT_DATE = date(2026, 12, 31)  # "today" for the open queue
HOLIDAYS = {date(2026, 12, 25)}

N_COUNTERPARTIES = 150  # [B] Appendix B
N_TRADES = 5000  # [B] Appendix B
N_HISTORICAL = 300  # [B] Appendix B: historical break tickets
N_OPEN = 25  # [A] today's open queue (includes the 5 hand-written anchor breaks)

BREAK_SHARES = {  # [B] six break types
    "ssi_mismatch": 0.28,
    "missing_or_wrong_allocation": 0.20,
    "price_or_quantity_mismatch": 0.17,
    "unmatched_confirmation": 0.15,
    "insufficient_securities": 0.11,
    "corporate_action_impact": 0.09,
}
ESCALATION_RATE = 0.35  # [B][D] ticket tags
COMPLIANCE_SHARE = 1 / 7  # [D] compliance: ~1 in 7 escalations reach compliance
PRECAUTIONARY_SHARE = 1 / 3  # [D] ops lead: ~1/3 of escalations are precautionary
OPEN_AFTER_T2_RATE = 0.06  # [B][D] ageing report
SETTLED_LATE_RATE = 0.10  # [A] resolved after settlement date but by T+2
MEAN_HANDS_ON_MIN = 13.5  # [D] ops lead "12-15 minutes" hands-on
MEAN_ELAPSED_MIN = 22.0  # [B][D] ticket timestamps
VAGUE_DESCRIPTION_RATE = 0.08  # [A] hard cases: reason code only
RECENT_SSI_CHANGE_RATE = 0.10  # [A] SSIs changed in the last 5 business days (SOP-001 rule)
BLOCK_TRADE_RATE = 0.05  # [A] share of filler trades booked as blocks
FX_TO_INR = {"INR": 1.0, "USD": 85.0, "EUR": 90.0, "GBP": 105.0}  # [A]

ANALYSTS = [f"AN-{i:02d}" for i in range(1, 19)]  # [D] 18 analysts on two shifts
DAY_SHIFT = ANALYSTS[:9]
LATE_SHIFT = ANALYSTS[9:]
NEW_JOINERS = ["AN-16", "AN-17", "AN-18"]  # [D] 3 joined in the last 6 months
CUSTODIANS = [f"Custodian {w}" for w in ("One", "Two", "Three", "Four", "Five", "Six", "Seven")]
FUNDS = [f"FUND-{i:03d}" for i in range(1, 61)]
TRADERS = [f"TR-{i:02d}" for i in range(1, 13)]

PREFIXES = [
    "Alder",
    "Aspen",
    "Birch",
    "Cedar",
    "Cobalt",
    "Coral",
    "Cypress",
    "Delta",
    "Ember",
    "Falcon",
    "Fern",
    "Garnet",
    "Granite",
    "Harbor",
    "Hazel",
    "Heron",
    "Indigo",
    "Iris",
    "Jade",
    "Juniper",
    "Kestrel",
    "Larch",
    "Linden",
    "Maple",
    "Marlin",
    "Meadow",
    "Onyx",
    "Orchid",
    "Osprey",
    "Pebble",
    "Pine",
    "Quartz",
    "Raven",
    "Redwood",
    "Saffron",
    "Sage",
    "Sequoia",
    "Sierra",
    "Slate",
    "Sparrow",
    "Spruce",
    "Summit",
    "Teak",
    "Thistle",
    "Tundra",
    "Umber",
    "Willow",
    "Wren",
    "Yarrow",
    "Zephyr",
]
SUFFIXES = {
    "CM": "Capital Markets",
    "SEC": "Securities",
    "BK": "Bank",
    "AM": "Asset Management",
    "BR": "Brokers",
}
COUNTRIES = [  # (country, currency, weight)  [A]
    ("IN", "INR", 45),
    ("US", "USD", 25),
    ("GB", "GBP", 10),
    ("DE", "EUR", 8),
    ("FR", "EUR", 6),
    ("NL", "EUR", 6),
]
CORPORATE_EVENTS = [  # with article, used as "affected by {event}"
    "a 2-for-1 stock split",
    "an interim dividend",
    "a merger",
    "a rights issue",
    "a 1-for-1 bonus issue",
]

# Hand-written anchor records kept stable for tests, the golden set and demos.
ANCHOR_SSI = [
    ("CP-ALPHA", "Alpha Capital Markets (synthetic)", "Custodian One", "ALPHXXXXXXX", "ACCT-11112222", "USD", "US"),
    ("CP-BETA", "Beta Securities (synthetic)", "Custodian Two", "BETAXXXXXXX", "ACCT-33334444", "INR", "IN"),
    ("CP-GAMMA", "Gamma Bank (synthetic)", "Custodian Three", "GAMMXXXXXXX", "ACCT-55556666", "EUR", "DE"),
]  # fmt: skip
ANCHOR_TRADES = [
    # id, cp, instrument, name, asset, side, qty, price, ccy, type
    ("TRD-10001", "CP-ALPHA", "US912828XYZ1", "Alpha Treasury 4.25% 2031 (synthetic)", "bond", "buy", 1_000_000, 99.875, "USD", "single"),
    ("TRD-10002", "CP-BETA", "INE000A01011", "Beta Industries Ltd (synthetic)", "equity", "sell", 50_000, 1450.0, "INR", "block"),
    ("TRD-10003", "CP-GAMMA", "XS0000000003", "Gamma Utilities 3.1% 2029 (synthetic)", "bond", "buy", 250_000, 101.52, "EUR", "single"),
    ("TRD-10004", "CP-ALPHA", "US0000000004", "Alpha Broad Market ETF (synthetic)", "etf", "buy", 12_000, 45.10, "USD", "single"),
    ("TRD-10005", "CP-BETA", "INE000A01055", "Beta Power Ltd (synthetic)", "equity", "buy", 8_000, 820.0, "INR", "single"),
]  # fmt: skip
ANCHOR_BREAKS = [
    # id, trade, cp, type, description, raised IST hh:mm
    ("BRK-0001", "TRD-10001", "CP-ALPHA", "ssi_mismatch", "Counterparty SSI shows a different custodian account than our record for this USD bond trade.", "09:15"),
    ("BRK-0002", "TRD-10002", "CP-BETA", "missing_or_wrong_allocation", "Block trade of 50,000 shares received without allocation across the three fund accounts.", "09:40"),
    ("BRK-0003", "TRD-10003", "CP-GAMMA", "price_or_quantity_mismatch", "Confirmation price 101.25 does not match booked price 101.52.", "10:05"),
    ("BRK-0004", "TRD-10004", "CP-ALPHA", "unmatched_confirmation", "Counterparty has not affirmed the confirmation; affirmation is late.", "10:30"),
    ("BRK-0005", "TRD-10005", "CP-BETA", "corporate_action_impact", "Pending trade affected by a 2-for-1 stock split announced yesterday (corporate action).", "11:00"),
]  # fmt: skip
ANCHOR_TRADE_DATE = date(2026, 12, 30)

SSI_COLUMNS = [
    "counterparty_id", "counterparty_name", "lei", "country", "currency", "custodian", "bic",
    "account_number", "effective_from", "last_changed_on", "classification", "data_owner",
]  # fmt: skip
TRADE_COLUMNS = [
    "trade_id", "trade_type", "parent_trade_id", "account_id", "counterparty_id", "instrument",
    "instrument_name", "asset_class", "side", "quantity", "price", "currency", "notional",
    "trade_date", "settlement_date", "settlement_cycle", "trader_id", "book",
]  # fmt: skip
BREAK_COLUMNS = [
    "break_id", "trade_id", "counterparty_id", "break_type", "severity", "source_channel",
    "description", "raised_at", "status", "analyst_id", "shift", "opened_at", "closed_at",
    "hands_on_minutes", "escalated", "escalated_to", "escalation_reason", "resolved_on",
    "outcome", "open_after_t2", "resolution_note",
]  # fmt: skip


# --------------------------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------------------------
def business_days(start: date, end: date) -> list[date]:
    days, d = [], start
    while d <= end:
        if d.weekday() < 5 and d not in HOLIDAYS:
            days.append(d)
        d += timedelta(days=1)
    return days


def add_business_days(d: date, n: int) -> date:
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5 and d not in HOLIDAYS:
            n -= 1
    return d


def quota(n: int, shares: dict[str, float]) -> dict[str, int]:
    """Split n into exact integer counts by share (largest remainder, deterministic)."""
    raw = {k: n * v for k, v in shares.items()}
    out = {k: math.floor(x) for k, x in raw.items()}
    for k in sorted(raw, key=lambda k: raw[k] - out[k], reverse=True)[: n - sum(out.values())]:
        out[k] += 1
    return out


def weighted_sample(rng: random.Random, items: list[Any], weights: list[float], k: int) -> list:
    """Exactly k items without replacement, more likely when weight is higher."""
    keyed = [(rng.random() ** (1.0 / w) if w > 0 else -1.0, i) for i, w in enumerate(weights)]
    keyed.sort(reverse=True)
    return [items[i] for _, i in keyed[:k]]


def at_ist(d: date, hh: int, mm: int) -> datetime:
    return datetime.combine(d, time(hh, mm), tzinfo=IST)


def iso(dt: datetime | None) -> str:
    return dt.isoformat(timespec="minutes") if dt else ""


def num(x: float) -> str:
    """Plain decimal, no exponent or rounding: 1000000 -> "1000000", 99.875 -> "99.875"."""
    return f"{x:.6f}".rstrip("0").rstrip(".")


def last4(account: str) -> str:
    return account[-4:]


# --------------------------------------------------------------------------------------------
# Records
# --------------------------------------------------------------------------------------------
@dataclass(eq=False)  # identity equality: allocations point back to their parent
class Trade:
    counterparty_id: str
    instrument: str
    instrument_name: str
    asset_class: str
    side: str
    quantity: float
    price: float
    currency: str
    trade_date: date
    trade_type: str = "single"
    account_id: str = ""
    parent: Trade | None = None
    trader_id: str = ""
    trade_id: str = ""
    children: list[Trade] = field(default_factory=list)

    @property
    def settlement_cycle(self) -> str:
        return "T+2" if self.asset_class == "bond" and self.currency == "EUR" else "T+1"

    @property
    def settlement_date(self) -> date:
        return add_business_days(self.trade_date, int(self.settlement_cycle[-1]))

    @property
    def notional(self) -> float:
        factor = 0.01 if self.asset_class == "bond" else 1.0  # bonds: quantity = face value
        return round(self.quantity * self.price * factor, 2)

    def row(self) -> dict[str, Any]:
        return {
            "trade_id": self.trade_id,
            "trade_type": self.trade_type,
            "parent_trade_id": self.parent.trade_id if self.parent else "",
            "account_id": self.account_id,
            "counterparty_id": self.counterparty_id,
            "instrument": self.instrument,
            "instrument_name": self.instrument_name,
            "asset_class": self.asset_class,
            "side": self.side,
            "quantity": num(self.quantity),
            "price": num(self.price),
            "currency": self.currency,
            "notional": f"{self.notional:.2f}",
            "trade_date": self.trade_date.isoformat(),
            "settlement_date": self.settlement_date.isoformat(),
            "settlement_cycle": self.settlement_cycle,
            "trader_id": self.trader_id,
            "book": f"{self.asset_class[:2].upper()}-{self.currency}",
        }


@dataclass(eq=False)
class Break:
    break_type: str
    trade: Trade
    description: str
    raised_at: datetime
    is_open: bool
    break_id: str = ""
    severity: str = "medium"
    source_channel: str = "matching_platform"
    analyst_id: str = ""
    shift: str = ""
    opened_at: datetime | None = None
    closed_at: datetime | None = None
    hands_on: float | None = None
    escalated: bool = False
    escalated_to: str = ""
    escalation_reason: str = ""
    resolved_on: date | None = None
    outcome: str = ""
    resolution_note: str = ""
    detail: dict[str, Any] = field(default_factory=dict)

    @property
    def open_after_t2(self) -> bool:
        return bool(
            self.resolved_on and self.resolved_on > add_business_days(self.trade.trade_date, 2)
        )

    def row(self) -> dict[str, Any]:
        return {
            "break_id": self.break_id,
            "trade_id": self.trade.trade_id,
            "counterparty_id": self.trade.counterparty_id,
            "break_type": self.break_type,
            "severity": self.severity,
            "source_channel": self.source_channel,
            "description": self.description,
            "raised_at": iso(self.raised_at),
            "status": "open" if self.is_open else "resolved",
            "analyst_id": self.analyst_id,
            "shift": self.shift,
            "opened_at": iso(self.opened_at),
            "closed_at": iso(self.closed_at),
            "hands_on_minutes": f"{self.hands_on:.1f}" if self.hands_on is not None else "",
            "escalated": "" if self.is_open else ("Y" if self.escalated else "N"),
            "escalated_to": self.escalated_to,
            "escalation_reason": self.escalation_reason,
            "resolved_on": self.resolved_on.isoformat() if self.resolved_on else "",
            "outcome": self.outcome,
            "open_after_t2": "" if self.is_open else ("Y" if self.open_after_t2 else "N"),
            "resolution_note": self.resolution_note,
        }


# --------------------------------------------------------------------------------------------
# Generator
# --------------------------------------------------------------------------------------------
class Generator:
    def __init__(self, seed: int = SEED) -> None:
        self.rng = random.Random(seed)
        self.ssi: list[dict[str, Any]] = []
        self.trades: list[Trade] = []
        self.breaks: list[Break] = []

    # ---------------- counterparties / SSI ----------------
    def make_counterparties(self) -> None:
        rng = self.rng
        used_accounts = {a[4] for a in ANCHOR_SSI}
        for cp_id, name, cust, bic, acct, ccy, country in ANCHOR_SSI:
            self.ssi.append(self._ssi_row(cp_id, name, country, ccy, cust, bic, acct, recent=False))
        combos = [(p, code) for p in PREFIXES for code in SUFFIXES]
        rng.shuffle(combos)
        for prefix, code in combos[: N_COUNTERPARTIES - len(ANCHOR_SSI)]:
            country, ccy, _ = rng.choices(COUNTRIES, weights=[c[2] for c in COUNTRIES])[0]
            while (acct := f"ACCT-{rng.randrange(10**7, 10**8)}") in used_accounts:
                pass
            used_accounts.add(acct)
            bic = (
                prefix[:4].upper().ljust(4, "X")
                + "XX"
                + "".join(rng.choices(string.ascii_uppercase, k=2))
                + "XXX"
            )
            self.ssi.append(
                self._ssi_row(
                    f"CP-{prefix.upper()}{code}",
                    f"{prefix} {SUFFIXES[code]} (synthetic)",
                    country,
                    ccy,
                    rng.choice(CUSTODIANS),
                    bic,
                    acct,
                    recent=rng.random() < RECENT_SSI_CHANGE_RATE,
                )
            )
        # Zipf-like activity: a few large counterparties trade much more than the rest.
        self.cp_weights = [1.0 / (rank + 1) ** 0.8 for rank in range(len(self.ssi))]
        self.ssi_by_id = {s["counterparty_id"]: s for s in self.ssi}

    def _ssi_row(self, cp_id, name, country, ccy, cust, bic, acct, *, recent: bool) -> dict:
        rng = self.rng
        if recent:
            changed = rng.choice(business_days(date(2026, 12, 23), EXTRACT_DATE))
        else:
            changed = date(2023, 1, 2) + timedelta(days=rng.randrange(0, 1430))
        lei = "SYN" + "".join(rng.choices(string.ascii_uppercase + string.digits, k=17))
        return {
            "counterparty_id": cp_id,
            "counterparty_name": name,
            "lei": lei,
            "country": country,
            "currency": ccy,
            "custodian": cust,
            "bic": bic,
            "account_number": acct,
            "effective_from": changed.isoformat(),
            "last_changed_on": changed.isoformat(),
            "classification": "CONFIDENTIAL",
            "data_owner": "SSI reference-data team",
        }

    def recently_changed(self, cp_id: str) -> bool:
        changed = date.fromisoformat(self.ssi_by_id[cp_id]["last_changed_on"])
        return changed >= business_days(date(2026, 12, 23), EXTRACT_DATE)[0]

    # ---------------- instruments and trades ----------------
    def make_instruments(self, n: int = 400) -> None:
        rng = self.rng
        cc = {"INR": "IN", "USD": "US", "EUR": "XS", "GBP": "GB"}
        self.instruments = []
        for i in range(1, n + 1):
            asset = rng.choices(["equity", "bond", "etf"], weights=[60, 25, 15])[0]
            ccy = rng.choices(["INR", "USD", "EUR", "GBP"], weights=[55, 25, 12, 8])[0]
            issuer = rng.choice(PREFIXES)
            if asset == "equity":
                name, base = (
                    f"{issuer} Industries Ltd (synthetic)",
                    rng.uniform(50, 4000) / FX_TO_INR[ccy] * (1 if ccy == "INR" else 1.5),
                )
            elif asset == "etf":
                name, base = f"{issuer} Index ETF (synthetic)", rng.uniform(20, 400)
            else:
                name, base = (
                    f"{issuer} {rng.choice([5.25, 6.1, 7.05, 3.4, 4.75])}% {rng.randint(2027, 2036)} (synthetic)",
                    rng.uniform(95, 105),
                )
            self.instruments.append((f"{cc[ccy]}SYN{i:06d}{i % 10}", name, asset, ccy, base))

    def _pick_cp(self, ccy: str) -> str:
        rng = self.rng
        if rng.random() < 0.8:
            pool = [
                (s["counterparty_id"], w)
                for s, w in zip(self.ssi, self.cp_weights, strict=True)
                if s["currency"] == ccy
            ]
            if pool:
                return rng.choices([p[0] for p in pool], weights=[p[1] for p in pool])[0]
        return rng.choices([s["counterparty_id"] for s in self.ssi], weights=self.cp_weights)[0]

    def new_trade(
        self, trade_date: date, *, asset: str | None = None, side: str | None = None
    ) -> Trade:
        rng = self.rng
        pool = [i for i in self.instruments if asset is None or i[2] == asset]
        inst_id, name, asset_class, ccy, base = rng.choice(pool)
        if asset_class == "bond":
            qty = rng.randrange(100_000, 5_000_001, 50_000)
            price = round(base * (1 + rng.gauss(0, 0.004)), 3)
        else:
            qty = max(10, round(rng.lognormvariate(math.log(3000), 1.0) / 10) * 10)
            price = round(base * (1 + rng.gauss(0, 0.01)), 2)
        return Trade(
            counterparty_id=self._pick_cp(ccy),
            instrument=inst_id,
            instrument_name=name,
            asset_class=asset_class,
            side=side or rng.choice(["buy", "sell"]),
            quantity=qty,
            price=price,
            currency=ccy,
            trade_date=trade_date,
            trader_id=rng.choice(TRADERS),
        )

    def add_children(self, parent: Trade, n: int, *, wrong_by: float = 0) -> None:
        rng = self.rng
        cuts = sorted(rng.sample(range(1, int(parent.quantity // 10)), n - 1))
        parts = [
            b - a for a, b in zip([0, *cuts], [*cuts, int(parent.quantity // 10)], strict=True)
        ]
        parts = [p * 10 for p in parts]
        # Put any error on the largest allocation (>= 1/4 of the block; the error is <= 10%),
        # so no allocation can go to zero or below.
        parts[parts.index(max(parts))] += wrong_by
        for fund, q in zip(rng.sample(FUNDS, n), parts, strict=True):
            parent.children.append(
                Trade(
                    counterparty_id=parent.counterparty_id,
                    instrument=parent.instrument,
                    instrument_name=parent.instrument_name,
                    asset_class=parent.asset_class,
                    side=parent.side,
                    quantity=q,
                    price=parent.price,
                    currency=parent.currency,
                    trade_date=parent.trade_date,
                    trade_type="allocation",
                    account_id=fund,
                    parent=parent,
                    trader_id=parent.trader_id,
                )
            )

    # ---------------- breaks ----------------
    def make_break(self, kind: str, trade_date: date, *, is_open: bool) -> Break:
        rng = self.rng
        detail: dict[str, Any] = {}
        if kind == "missing_or_wrong_allocation":
            t = self.new_trade(trade_date, asset=rng.choice(["equity", "etf"]))
            t.trade_type = "block"
            t.quantity = max(t.quantity, 3000)
            n = rng.randint(2, 4)
            if rng.random() < 0.5:
                detail["variant"] = "missing"
                detail["funds"] = n
            else:
                detail["variant"] = "wrong"
                wrong = rng.choice([-1, 1]) * rng.randrange(10, max(20, int(t.quantity * 0.1)), 10)
                self.add_children(t, n, wrong_by=wrong)
                detail["sum"] = sum(c.quantity for c in t.children)
        elif kind == "insufficient_securities":
            t = self.new_trade(trade_date, side="sell")
        elif kind == "corporate_action_impact":
            t = self.new_trade(trade_date, asset="equity")
        else:
            t = self.new_trade(trade_date)

        description = self.describe(kind, t, detail)
        if rng.random() < VAGUE_DESCRIPTION_RATE:
            description = rng.choice(
                [
                    "Matching platform reason code MISC-99; counterparty has raised a query by email.",
                    "Trade flagged by the custodian as at risk; no reason given.",
                    "Counterparty ops called about this trade; asked us to check our side.",
                ]
            )
            detail["vague"] = True

        sd = t.settlement_date
        if is_open:
            raised = at_ist(EXTRACT_DATE, rng.randint(9, 11), rng.randrange(0, 60, 5))
        elif rng.random() < 0.6:
            raised = at_ist(trade_date, rng.randint(11, 18), rng.randrange(0, 60, 5))
        else:
            raised = at_ist(sd, rng.randint(9, 12), rng.randrange(0, 60, 5))
        b = Break(kind, t, description, raised, is_open, detail=detail)
        b.source_channel = (
            "matching_platform"
            if kind == "unmatched_confirmation"
            else rng.choices(
                ["matching_platform", "counterparty_email", "custodian"], weights=[70, 20, 10]
            )[0]
        )
        if kind == "corporate_action_impact" and rng.random() < 0.5:
            b.source_channel = "custodian"
        notional_inr = t.notional * FX_TO_INR[t.currency]
        # [A] bands: high >= INR 5 crore, low < INR 25 lakh
        if notional_inr >= 5e7 or (
            kind == "ssi_mismatch" and self.recently_changed(t.counterparty_id)
        ):
            b.severity = "high"
        elif notional_inr < 2.5e6 and kind != "insufficient_securities":
            b.severity = "low"
        return b

    def other_bic(self, ours: str) -> str:
        """A different, obviously synthetic BIC ("XX" is not a real country code)."""
        while (bic := "".join(self.rng.choices(string.ascii_uppercase, k=4)) + "XXSYXXX") == ours:
            pass
        return bic

    def describe(self, kind: str, t: Trade, detail: dict[str, Any]) -> str:
        rng = self.rng
        ssi = self.ssi_by_id[t.counterparty_id]
        if kind == "ssi_mismatch":
            other = rng.choice([c for c in CUSTODIANS if c != ssi["custodian"]])
            fake_last4 = f"{rng.randrange(10000):04d}"
            return rng.choice(
                [
                    f"Counterparty confirmation shows {other} (account ending {fake_last4}) but our SSI "
                    f"for {t.counterparty_id} is {ssi['custodian']} (account ending "
                    f"{last4(ssi['account_number'])}) for this {t.currency} {t.asset_class} trade.",
                    f"Settlement instruction mismatch: counterparty BIC {self.other_bic(ssi['bic'])} "
                    f"differs from our standing instruction BIC {ssi['bic']}.",
                    f"Counterparty says they moved custodian to {other}; our SSI record still shows "
                    f"{ssi['custodian']}.",
                ]
            )
        if kind == "missing_or_wrong_allocation":
            if detail["variant"] == "missing":
                return (
                    f"Block trade of {t.quantity:,.0f} units received without allocation across the "
                    f"{detail['funds']} fund accounts."
                )
            return (
                f"Allocations for this block sum to {detail['sum']:,.0f} against a block quantity "
                f"of {t.quantity:,.0f}."
            )
        if kind == "price_or_quantity_mismatch":
            if rng.random() < 0.6:
                tol = rng.random() < 0.15  # some within the SOP-003 0.01% tolerance
                diff = rng.uniform(0.00002, 0.0001) if tol else rng.uniform(0.0005, 0.01)
                cp_price = round(
                    t.price * (1 + rng.choice([-1, 1]) * diff), 3 if t.asset_class == "bond" else 2
                )
                if cp_price == t.price:
                    cp_price = round(t.price + 0.01, 2)
                detail["within_tolerance"] = tol
                return f"Confirmation price {num(cp_price)} does not match booked price {num(t.price)}."
            cp_qty = t.quantity + rng.choice([-1, 1]) * rng.randrange(
                10, max(20, int(t.quantity * 0.2)), 10
            )
            if cp_qty <= 0:
                cp_qty = t.quantity + 10
            return f"Confirmation quantity {cp_qty:,.0f} does not match booked quantity {t.quantity:,.0f}."
        if kind == "unmatched_confirmation":
            return rng.choice(
                [
                    f"Counterparty has not affirmed the confirmation; affirmation is {rng.randint(2, 9)} hours late.",
                    "Confirmation still unmatched at the platform two hours before cut-off.",
                    "Counterparty has not confirmed the trade after two chases.",
                ]
            )
        if kind == "insufficient_securities":
            short = rng.randrange(10, max(20, int(t.quantity * 0.6)), 10)
            return (
                f"Insufficient securities: our delivery of {t.quantity:,.0f} {t.instrument} is short "
                f"by {short:,.0f} on settlement date."
            )
        event = rng.choice(CORPORATE_EVENTS)
        detail["event"] = event
        when = rng.choice(["yesterday", "this morning", "two days ago"])
        return f"Pending trade affected by {event} announced {when} (corporate action)."

    # ---------------- outcomes for historical tickets ----------------
    def resolve_history(self, hist: list[Break]) -> None:
        rng = self.rng
        for b in hist:
            hour = b.raised_at.hour
            pool = DAY_SHIFT if hour < 16 else LATE_SHIFT
            b.analyst_id = rng.choice(pool)
            b.shift = "day" if hour < 16 else "late"

        # Escalations: exactly 35%, weighted by type, new joiners and recent SSI changes.
        type_w = {
            "ssi_mismatch": 1.0, "missing_or_wrong_allocation": 0.6, "price_or_quantity_mismatch": 0.8,
            "unmatched_confirmation": 1.0, "insufficient_securities": 2.0, "corporate_action_impact": 2.2,
        }  # fmt: skip

        def esc_w(b: Break) -> float:
            w = type_w[b.break_type]
            w *= 1.8 if b.analyst_id in NEW_JOINERS else 1.0
            w *= (
                4.0
                if b.break_type == "ssi_mismatch" and self.recently_changed(b.trade.counterparty_id)
                else 1.0
            )
            w *= 2.0 if b.detail.get("vague") else 1.0
            return w

        escalated = weighted_sample(
            rng, hist, [esc_w(b) for b in hist], round(len(hist) * ESCALATION_RATE)
        )
        n_comp = round(len(escalated) * COMPLIANCE_SHARE)
        comp_w = {"ssi_mismatch": 3.0, "corporate_action_impact": 1.0}
        to_comp = weighted_sample(
            rng, escalated, [comp_w.get(b.break_type, 0.5) for b in escalated], n_comp
        )
        seniors = [b for b in escalated if b not in to_comp]
        n_prec = round(len(escalated) * PRECAUTIONARY_SHARE)
        prec = weighted_sample(
            rng, seniors, [3.0 if b.analyst_id in NEW_JOINERS else 1.0 for b in seniors], n_prec
        )
        reasons = {
            "ssi_mismatch": "ssi_changed_recently",
            "missing_or_wrong_allocation": "allocation_late_before_cutoff",
            "price_or_quantity_mismatch": "outside_tolerance_trader_check",
            "unmatched_confirmation": "counterparty_unresponsive",
            "insufficient_securities": "funding_or_borrow_decision",
            "corporate_action_impact": "entitlement_interpretation",
        }
        for b in escalated:
            b.escalated = True
            if b in to_comp:
                b.escalated_to = "compliance"
                b.escalation_reason = rng.choice(
                    ["outbound_message_review", "confidential_data_in_thread"]
                )
            else:
                b.escalated_to = "senior"
                b.escalation_reason = "precautionary" if b in prec else reasons[b.break_type]
            if b.break_type == "ssi_mismatch" and b.escalated_to == "senior" and b not in prec:
                b.escalation_reason = (
                    "ssi_changed_recently"
                    if self.recently_changed(b.trade.counterparty_id)
                    else "sop_conflict"
                )

        # Outcomes: exactly 6% open after T+2 and 10% settled late; the rest on time.
        late_w = {
            "insufficient_securities": 3.0, "unmatched_confirmation": 2.0, "corporate_action_impact": 2.0,
            "ssi_mismatch": 1.2, "missing_or_wrong_allocation": 0.8, "price_or_quantity_mismatch": 0.6,
        }  # fmt: skip
        fail_w = [late_w[b.break_type] * (1.5 if b.escalated else 1.0) for b in hist]
        fails = weighted_sample(rng, hist, fail_w, round(len(hist) * OPEN_AFTER_T2_RATE))
        rest = [b for b in hist if b not in fails]
        # "Late but by T+2" only exists for T+1 trades.
        lw = [late_w[b.break_type] if b.trade.settlement_cycle == "T+1" else 0 for b in rest]
        lates = weighted_sample(rng, rest, lw, round(len(hist) * SETTLED_LATE_RATE))
        for b in hist:
            t2 = add_business_days(b.trade.trade_date, 2)
            sd = b.trade.settlement_date
            if b in fails:
                b.resolved_on = add_business_days(t2, rng.randint(1, 3))
                b.outcome = "open_after_t2"
            elif b in lates:
                b.resolved_on = add_business_days(sd, 1)
                b.outcome = "settled_late_within_t2"
            else:
                b.resolved_on = rng.choice(sorted({b.raised_at.date(), sd}))
                b.outcome = "settled_on_time"

        # Effort and elapsed time, scaled to the baseline means.
        mult = {
            "ssi_mismatch": 1.0, "missing_or_wrong_allocation": 0.8, "price_or_quantity_mismatch": 0.9,
            "unmatched_confirmation": 0.7, "insufficient_securities": 1.3, "corporate_action_impact": 1.6,
        }  # fmt: skip
        hands = [
            rng.lognormvariate(0, 0.45)
            * mult[b.break_type]
            * (1.4 if b.escalated else 1.0)
            * (1.25 if b.analyst_id in NEW_JOINERS else 1.0)
            for b in hist
        ]
        waits = [
            rng.lognormvariate(0, 0.8) * (1.5 if b.break_type == "unmatched_confirmation" else 1.0)
            for b in hist
        ]
        hs = MEAN_HANDS_ON_MIN * len(hist) / sum(hands)
        ws = (MEAN_ELAPSED_MIN - MEAN_HANDS_ON_MIN) * len(hist) / sum(waits)
        for b, h, w in zip(hist, hands, waits, strict=True):
            b.hands_on = max(2.0, round(h * hs, 1))
            elapsed = b.hands_on + max(0.5, round(w * ws, 1))
            b.opened_at = b.raised_at + timedelta(minutes=rng.randrange(5, 65, 5))
            b.closed_at = b.opened_at + timedelta(minutes=round(elapsed))
            b.resolution_note = self.note(b)

    def note(self, b: Break) -> str:
        rng = self.rng
        t = b.trade
        base = {
            "ssi_mismatch": rng.choice(
                [
                    "Counterparty amended their SSI to match our record; trade released.",
                    "Our SSI was stale; reference-data team updated it after a four-eyes check.",
                ]
            ),
            "missing_or_wrong_allocation": (
                f"Allocation received from the investment manager and split across "
                f"{len(t.children) or b.detail.get('funds', 3)} accounts."
            ),
            "price_or_quantity_mismatch": (
                "Difference within the 0.01% tolerance; accepted with a note per SOP-003."
                if b.detail.get("within_tolerance")
                else "Trader confirmed our booking; counterparty corrected the confirmation."
            ),
            "unmatched_confirmation": f"Counterparty affirmed after chase number {rng.randint(1, 3)}.",
            "insufficient_securities": rng.choice(
                [
                    "Partial delivery agreed; balance borrowed via the securities lending desk.",
                    "Delivery deferred to the next day by agreement with the counterparty.",
                ]
            ),
            "corporate_action_impact": (
                f"Entitlement recomputed for {b.detail.get('event', 'the corporate action')}; "
                "counterparty agreed the revised quantity."
            ),
        }[b.break_type]
        parts = [base]
        if b.escalated:
            parts.append(
                f"Escalated to {b.escalated_to} ({b.escalation_reason.replace('_', ' ')})."
            )
        if b.outcome == "open_after_t2":
            parts.append(
                f"Open after T+2; resolved {b.resolved_on.isoformat()}. Penalty may apply."
            )
        elif b.outcome == "settled_late_within_t2":
            parts.append(f"Missed settlement date; settled {b.resolved_on.isoformat()}.")
        return " ".join(parts)

    # ---------------- orchestration ----------------
    def run(self) -> None:
        rng = self.rng
        self.make_counterparties()
        self.make_instruments()

        # Anchors first: stable ids used by tests, the golden set and demos.
        anchor_trades = {}
        for tid, cp, inst, name, asset, side, qty, price, ccy, ttype in ANCHOR_TRADES:
            t = Trade(cp, inst, name, asset, side, qty, price, ccy, ANCHOR_TRADE_DATE, trade_type=ttype,
                      trader_id="TR-01", trade_id=tid)  # fmt: skip
            anchor_trades[tid] = t
        anchors = []
        for bid, tid, _cp, kind, desc, hhmm in ANCHOR_BREAKS:
            hh, mm = map(int, hhmm.split(":"))
            b = Break(
                kind, anchor_trades[tid], desc, at_ist(EXTRACT_DATE, hh, mm), True, break_id=bid
            )
            anchors.append(b)

        hist_days = business_days(date(2026, 12, 1), date(2026, 12, 23))
        hist: list[Break] = []
        for kind, n in quota(N_HISTORICAL, BREAK_SHARES).items():
            hist += [self.make_break(kind, rng.choice(hist_days), is_open=False) for _ in range(n)]
        open_quota = quota(N_OPEN, BREAK_SHARES)
        for a in anchors:
            open_quota[a.break_type] -= 1
        opened: list[Break] = []
        for kind, n in open_quota.items():
            opened += [self.make_break(kind, date(2026, 12, 30), is_open=True) for _ in range(n)]
        self.resolve_history(hist)

        # Trades: anchors, break trades (+ their allocations), then filler up to N_TRADES.
        generated: list[Trade] = []
        for b in hist + opened:
            generated.append(b.trade)
            generated += b.trade.children
        all_days = business_days(date(2026, 12, 1), date(2026, 12, 30))
        while len(anchor_trades) + len(generated) < N_TRADES:
            room = N_TRADES - len(anchor_trades) - len(generated)
            t = self.new_trade(rng.choice(all_days))
            generated.append(t)
            if room >= 4 and rng.random() < BLOCK_TRADE_RATE and t.asset_class != "bond":
                t.trade_type = "block"
                t.quantity = max(t.quantity, 3000)
                self.add_children(t, rng.randint(2, min(4, room - 1)))
                generated += t.children
        order = sorted(range(len(generated)), key=lambda i: (generated[i].trade_date, i))
        for n, i in enumerate(order):
            generated[i].trade_id = f"TRD-{10006 + n}"
        self.trades = list(anchor_trades.values()) + sorted(
            generated, key=lambda t: int(t.trade_id[4:])
        )

        others = sorted(hist + opened, key=lambda b: (b.raised_at, b.trade.trade_id))
        for n, b in enumerate(others):
            b.break_id = f"BRK-{6 + n:04d}"
        self.breaks = anchors + others

    def write(self, out_dir: Path) -> dict[str, Path]:
        out_dir.mkdir(parents=True, exist_ok=True)
        files = {
            "ssi": (out_dir / "ssi.csv", SSI_COLUMNS, self.ssi),
            "trades": (out_dir / "trades.csv", TRADE_COLUMNS, [t.row() for t in self.trades]),
            "breaks": (out_dir / "breaks.csv", BREAK_COLUMNS, [b.row() for b in self.breaks]),
        }
        for path, cols, rows in files.values():
            with path.open("w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
                w.writeheader()
                w.writerows(rows)
        return {k: v[0] for k, v in files.items()}


def generate(out_dir: Path, seed: int = SEED) -> dict[str, Path]:
    g = Generator(seed)
    g.run()
    return g.write(out_dir)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=REPO_ROOT / "data")
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    for name, path in generate(args.out, args.seed).items():
        rows = sum(1 for _ in path.open(encoding="utf-8")) - 1
        print(f"{name:7} {rows:5d} rows -> {path}")


if __name__ == "__main__":
    main()
