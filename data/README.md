# data/ — synthetic data pack

> **SYNTHETIC ONLY.** Every counterparty, trade, account number and ticket here is invented. No real
> client, counterparty or account data may ever be committed to this folder.

The files are **generated**. Do not edit them by hand. Regenerate them with:

```bash
cd backend && uv run sdc-gen-data      # or: make data   (seed 20261231, deterministic)
```

A test (`backend/tests/test_datagen.py`) fails if a committed file differs from a fresh generation,
or if any distribution below drifts.

## Files

| File | Rows | Stands in for | Notes |
|------|------|---------------|-------|
| `ssi.csv` | 150 | SSI database | **CONFIDENTIAL.** Contains PII-like account numbers. Read only through the SSI lookup, which masks them |
| `trades.csv` | 5,000 | Trade capture (booked trades) | Includes block trades and their allocations |
| `breaks.csv` | 325 | Break tickets | 300 historical tickets with outcomes, plus 25 open breaks for today (2026-12-31) |
| `sops/*.md` | 4 | Ops wiki SOPs | Hand-written, not generated |

Sizes follow the brief's Appendix B: 150 counterparties, 5,000 trades, 300 historical tickets.

## Distributions and where they come from

Markers match the docs: **S** said by the client · **A** our assumption · **B** project brief.

| What | Value in the data | Source |
|------|-------------------|--------|
| Break-type mix | SSI 28% · allocation 20% · price/qty 17% · unmatched 15% · insufficient 11% · corporate action 9% (exact on the 300 tickets) | **B** |
| Escalated | 105 of 300 = **35%** | **S** ticket tags ([discovery](../docs/01-discovery/README.md)) |
| … to compliance | 15 = **1 in 7** of escalations | **S** compliance officer |
| … precautionary | 35 = **⅓** of escalations, skewed to the 3 newest analysts (AN-16 to AN-18) | **S** ops lead |
| Open after T+2 | 18 of 300 = **6%** (`outcome = open_after_t2`) | **S** ageing report |
| Settled late, within T+2 | 30 of 300 = 10% | **A** |
| Ticket elapsed time (`closed_at − opened_at`) | mean **22.0 min**, median ~20 | **S** ticket timestamps |
| Analyst hands-on time (`hands_on_minutes`) | mean **13.5 min**, median ~11 | **S** ops lead "12–15" |
| Analysts | 18 (AN-01 to AN-18): day shift AN-01 to 09, late shift AN-10 to 18 | **S** Head of Ops |
| Settlement cycle | T+1, except EUR bonds at T+2 | **A** |
| SSIs changed in the last 5 business days | ~10% of counterparties (the SOP-001 escalation rule) | **A** |
| Vague descriptions ("reason code MISC-99") | ~8% of breaks: hard cases for triage | **A** |
| Severity | high ≥ ₹5 crore notional or a recently changed SSI; low < ₹25 lakh | **A** |
| Trading calendar | Business days in Dec 2026; 25 Dec is a holiday | **A** |

Because the client's own numbers are baked in, the Day 2 baseline check on `breaks.csv` reproduces
22 / 13.5 min, 35% and 6%. That confirms the *pack*, not the client: real ticket data still has to
turn S into M.

## Columns

**`breaks.csv`.** The agent only ever sees `break_id, trade_id, counterparty_id, description,
raised_at, status`. Every other column is a **label or history**: it is used for evals and baselines
(`DataStore.get_ticket`) and is never shown to the copilot.

| Column | Meaning |
|--------|---------|
| `break_type` | True break type: the triage label |
| `severity` | low / medium / high |
| `source_channel` | matching_platform / counterparty_email / custodian |
| `description` | What the analyst sees. Only last-4 account digits, never full numbers |
| `raised_at` | When the break was flagged (IST) |
| `status` | `resolved` (historical) or `open` (today's queue) |
| `analyst_id`, `shift` | Who handled it, and on which shift |
| `opened_at`, `closed_at` | Ticket timestamps: elapsed handling time, including waits |
| `hands_on_minutes` | Analyst effort from the activity log |
| `escalated`, `escalated_to`, `escalation_reason` | Y/N; senior or compliance; why |
| `resolved_on`, `outcome`, `open_after_t2` | Resolution date; settled_on_time / settled_late_within_t2 / open_after_t2 |
| `resolution_note` | What fixed it: the basis for golden-set expected actions |

**`trades.csv`.**
- `trade_type` is `single`, `block` or `allocation`. Allocations carry a `parent_trade_id` and a
  fund `account_id`, and a healthy block's allocations sum to its quantity.
- Every *allocation* break points at a block that is unbalanced: either no allocations at all, or
  allocations that sum to the wrong total.
- For bonds, `quantity` is face value and `notional = quantity × price / 100`.
- Instrument ids look like `INSYN0001234`. The "SYN" marks them as synthetic so they cannot collide
  with real ISINs.

**`ssi.csv`.**
- Holds `counterparty_id`, name, a synthetic LEI (`SYN…`), country, currency, custodian, BIC, the
  account number, `last_changed_on`, and classification `CONFIDENTIAL`.
- BICs use the invalid country code `XX`, so they cannot be real.

## Anchor records

`BRK-0001` to `BRK-0005`, `TRD-10001` to `TRD-10005`, and `CP-ALPHA`, `CP-BETA` and `CP-GAMMA` are
hand-written and stay stable across regenerations. Tests, `backend/evals/golden_set.jsonl` and demos
depend on them. They sit in today's open queue (trade date 2026-12-30).

## Not generated yet (from Appendix B)

Counterparty emails (with injection attempts), confirmation PDFs, policy extracts, more SOPs, and the
mock Settlement Core response files. These are needed for Sprint 2–3 work.
