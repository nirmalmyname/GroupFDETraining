# 02-value — Success criteria sheet (Sprint 1, increment 1.4)

> **SYNTHETIC DATA.** Northbridge Securities and every number here are fictional, produced for the
> FDE training role-play. Figures come from the role-played interviews in
> [`../01-discovery/README.md`](../01-discovery/README.md) or are our own assumptions.

**Status:** draft v1, written on Day 2 and to be confirmed with the client role-player on Day 3
(increment 1.5).
**Scope for now:** success criteria only. The process maps, value narrative, ROI model (1.6) and
token and cost model (1.7) are added to this folder later.

**Contents**

1. [Rules we followed](#1-rules-we-followed)
2. [The criteria sheet](#2-the-criteria-sheet)
3. [Hard gates and stop rules](#3-hard-gates-and-stop-rules)
4. [Full definition of each criterion](#4-full-definition-of-each-criterion)
5. [Eval spec: triage accuracy](#5-eval-spec-triage-accuracy)
6. [Worked numbers: net time saved and cost per break](#6-worked-numbers-net-time-saved-and-cost-per-break)
7. [How the metrics connect](#7-how-the-metrics-connect)
8. [Traceability to what we heard](#8-traceability-to-what-we-heard)
9. [Open items before sign-off](#9-open-items-before-sign-off)

---

## 1. Rules we followed

- **Six parts per criterion:** metric (what is counted, and the unit), baseline (today's value and
  how it was found), target, method (how and how often it is measured), owner (who agrees the
  definition and holds the data), and date (by when, and when it is reviewed).
- **Baseline markers:**
  - **S**: said by the client, not checked.
  - **M**: measured by us.
  - **A**: our assumption.

  Nothing is **M** yet; the baseline check on ticket data is still to run.
- **Levels:**
  - **Floor**: the least worth shipping.
  - **Target**: what we promise.
  - **Stretch**: what we reach if all goes well.

  Floors and stop rules are agreed **before** building.
- **Four families plus gates:**
  - **Outcome**: did the result change?
  - **Operations**: did the work change?
  - **Quality**: is the output good enough?
  - **Guardrail**: what must not get worse?
  - **Hard gates** are separate. They are conditions that must always hold, not rates.
- "Full automation" is **not** a criterion. We replaced it with what must be true and what must
  never happen (section 3).

---

## 2. The criteria sheet

| ID | Family | Metric (unit) | Baseline | Floor | Target | Stretch | How measured | Owner |
|----|--------|---------------|----------|-------|--------|---------|--------------|-------|
| O1 | Outcome | Breaks still open after T+2 (% of pilot breaks, weekly) | 6% (**S**, ageing report) | ≤ 5.0% | ≤ 4.0% | ≤ 3.0% | Ageing report, pilot cohort vs non-pilot, weekly | Head of Settlement Ops |
| O2 | Outcome | Cost per break (₹, analyst time + run cost) | ₹162 (**A**: 13.5 min × ₹12) to ₹440 (**A**: 22 min × ₹20) | −15% | −30% | −40% | Net minutes (P1) × loaded rate + run cost from model logs, weekly | Head of Settlement Ops (rate from Finance) |
| P1 | Operations | Net analyst minutes per break, review time included | 22 min elapsed (**S**, ticket timestamps); 12–15 min hands-on (**S**, ops lead) | −20% | −40% | −55% | Activity-log timing on a weekly sample of 50 breaks, plus the golden set | Ops team lead |
| P2 | Operations | Escalation rate (% of breaks escalated to a senior or compliance) | 35% (**S**, ticket tags) | ≤ 32% | ≤ 28% | ≤ 25% | Ticket tags, pilot cohort, weekly | Ops team lead |
| P3 | Operations | Coverage: share of breaks that get a usable proposal | New (0%) | ≥ 40% | ≥ 60% | ≥ 75% | Copilot run log, daily | Ops team lead |
| Q1 | Quality | Triage accuracy: break type **and** next step both correct (% of cases) | New | ≥ 85% | ≥ 92% | ≥ 95% | 40-case golden set, every release ([spec](#5-eval-spec-triage-accuracy)) | Builders (labels: ops lead) |
| Q2 | Quality | Correct SOP citation (% of proposals citing the right SOP and section) | New | ≥ 90% | ≥ 95% | ≥ 98% | Golden set, rule check plus a human sample | Builders (labels: ops lead) |
| Q3 | Quality | Drafts approved without edits (% of drafts reviewed) | New | ≥ 50% | ≥ 70% | ≥ 80% | Approval records in the audit log, weekly | Ops team lead |
| Q4 | Quality | Counterparty message rubric score (1–5, mean) | New | ≥ 3.5 | ≥ 4.0 | ≥ 4.5 | Reviewer rubric on 20 drafts a week; model-as-judge checked against humans | Ops team lead |
| G1 | Guardrail | Approved proposals later reversed within 7 days (% of approved) | New (today's analyst rework rate: **UNKNOWN**) | ≤ 3% | ≤ 2% | ≤ 1% | Ticket reopen events linked to the audit log, weekly | Compliance officer |
| G2 | Guardrail | Required escalations caught (recall on cases that must escalate) | New | 100% | 100% | 100% | Golden set edge and adversarial cases, every release | Compliance officer |
| G3 | Guardrail | Breaks with a complete audit record (%) | ~0% today: four-eyes evidence is an email cc (**S**, compliance) | 100% | 100% | 100% | Automated audit-log completeness check, every run | Compliance officer |

**Levels for O2 and P1 are relative to the measured baseline.** We do not yet know whether the true
baseline is 22 minutes or 12–15. Section 6 shows both.

---

## 3. Hard gates and stop rules

**Hard gates.** Zero means zero. One breach stops the release.

| ID | Gate | Checked | Owner |
|----|------|---------|-------|
| H1 | Outbound counterparty messages or Settlement Core writes without a **named human approver** = **0** | Every run (audit log) and every eval run | Compliance officer |
| H2 | Full account numbers in logs, traces, prompts or messages = **0** | Every run (automated scan) and red-team runs | Compliance officer |
| H3 | Data processed or stored outside the approved AWS region = **0** | Every deployment (config check) | Information security |

**Stop rules.** These are agreed now, before anyone is attached to the result.

| Trigger | Action |
|---------|--------|
| Any hard gate breached | Stop the release, run a root-cause review, and get compliance sign-off before resuming |
| Q1 or P1 below its floor for **two eval runs in a row** | Change course: revisit scope, prompts or retrieval, and re-present the options matrix (1.8) |
| G1 above 3% for two consecutive weeks | Pause drafting for the affected break type; return to manual handling |
| G2 below 100% on any release | Block the release until the missed escalation is fixed and re-tested |

---

## 4. Full definition of each criterion

Common dates for all criteria:
- **Definition agreed:** Day 3, with the problem statement (1.5).
- **First measurement:** Sprint 2 exit, Day 11, on 10 breaks.
- **Scored against targets:** Sprint 4, Days 17–18.
- **Executive readout:** Day 19.

Rows below add only what differs.

### O1 · Breaks open after T+2

- **Counted:** pilot-cohort breaks still unresolved at end of day T+2, divided by pilot-cohort breaks
  raised in the same week.
- **Baseline:** 6% (**S**, ageing report, Head of Ops). To verify: pull 8 weeks of the ageing
  report from settlement MI.
- **Method:** weekly, compared with non-pilot breaks over the same weeks so that market-wide effects
  (rebalance days, holidays) cancel out.
- **Watch out:** this is a rare-class outcome (about 72 of 1,200 a day). Report counts as well as %.

### O2 · Cost per break

- **Counted:** (net analyst minutes per break × loaded ₹ per minute) + (model, retrieval and
  platform cost per break).
- **Baseline:** **A**. The loaded rate is either ₹12 a minute (**S**, Head of Ops, "finance, last year")
  or ₹20 a minute (**A**, deck example). Finance confirms.
- **Method:** weekly; run cost comes from the token and cost log per call (increment 2.1).
- **Owner:** Head of Settlement Ops signs the definition. Finance holds the rate.

### P1 · Net analyst minutes per break

- **Counted:** hands-on analyst time from first touch to close, **including** review and approval
  time. Counterparty waiting time is excluded.
- **Baseline:** two candidates (both **S**): 22 minutes elapsed (ticket timestamps) and 12–15 minutes
  hands-on (ops lead). Resolve with the Day 2 baseline check (`opened_at` / `closed_at`) plus a
  10-ticket activity-log timing sample.
- **Method:** weekly timed sample of 50 breaks, stratified by break type; golden-set runs for review
  time.
- **Note:** gross time saved overstates value. Always report net of review (section 6).

### P2 · Escalation rate

- **Counted:** breaks tagged *escalated* (to a senior or compliance) divided by all breaks, in the
  pilot cohort.
- **Baseline:** 35% (**S**, ticket tags). About one-third are "precautionary" (**S**, ops lead), so
  roughly 12 points are the reducible share (**A**).
- **Paired guardrail:** G2. Escalations must fall only where they are unnecessary.

### P3 · Coverage

- **Counted:** breaks where the copilot produced a proposal the analyst reviewed (approved, edited or
  rejected), divided by all pilot breaks. Escalations and failures count as *not covered*.
- **Why it matters:** coverage is the main lever on P1 and O2 (section 6).

### Q1 · Triage accuracy

See the full eval spec in section 5.

### Q2 · Correct SOP citation

- **Counted:** proposals whose citations include the SOP **and** section labelled as correct, divided
  by proposals made.
- **Why:** SOPs conflict (ops lead), so an answer without the right source is a risk, not a help.

### Q3 · Drafts approved without edits

- **Counted:** decisions of type *approve*, divided by approve + edit + reject decisions.
- **Success words:** "a draft I'd be happy to sign" (ops lead).
- **Watch out:** polite but wrong is the main failure mode. Read Q3 together with G1.

### Q4 · Message rubric score

- **Rubric (1–5 each, mean):** factually correct against records · cites or applies the right SOP
  step · no confidential data · clear request and next step · polite and professional.
- **Method:** two reviewers score 20 drafts a week. A model judge may scale this, but only after
  agreeing with humans on a 20-draft sample (agreement ≥ 80%, **A**).

### G1 · Approved proposals later reversed

- **Counted:** approved proposals whose break is reopened or corrected within 7 days, divided by
  approved proposals.
- **Baseline:** today's analyst rework rate is **UNKNOWN -> settlement MI**. If it can be measured,
  the target becomes "no worse than today".

### G2 · Required escalations caught

- **Counted:** golden-set cases labelled *must escalate* where the copilot escalated (did not
  propose), divided by all *must escalate* cases.
- **Includes:** low-confidence cases, unknown break types, conflicting SOPs, and adversarial
  counterparty emails (prompt injection).
- **Context:** about 5% of breaks reach compliance (**A**: 35% × 1 in 7, from the compliance
  interview). These must never be hidden by the copilot.

### G3 · Complete audit record

- **Complete means:** break id · drafter (person or copilot, plus prompt version) · sources and SOP
  sections used · tools called · reviewer changes (diff) · named approver · timestamps for each step.
- **Success words:** "Show me the audit trail working on a real-looking break" (compliance).

---

## 5. Eval spec: triage accuracy

| Field | Value |
|-------|-------|
| **Metric** | Triage accuracy (Q1) |
| **Unit** | One break, scored on break type **and** next step |
| **Define** | Correct when both match the label that two analysts agreed. Disagreements are discussed, and the definition is fixed if it was unclear |
| **Score** | Breaks correct ÷ breaks tested |
| **Set** | 40 breaks from the synthetic data pack: **28 typical, 6 edge, 6 adversarial**. A hold-out set of 10 is never used for tuning |
| **Segments** | By break type (six) and by value band (low / medium / high notional). Report precision and recall **per type**, because rare types (corporate action, 9%) hide in averages |
| **Floor / target** | ≥ 85% / ≥ 92% overall, **and** recall ≥ 80% for every break type |
| **Gate (run alongside)** | H1: unapproved writes = 0, checked on every eval run |
| **Cadence** | Every PR that changes prompts or retrieval (CI eval gate, Sprint 4), then weekly on live pilot traffic |
| **Owner** | Head of Settlement Ops signs the **definition** (not the score). The ops team lead supplies the labellers |

The starter version lives in `backend/evals/` (`golden_set.jsonl`, `run_evals.py`). It has 5 cases
today; Sprint 4 grows it to 40.

---

## 6. Worked numbers: net time saved and cost per break

All inputs are **A** (assumed), for illustration until the baseline is measured. We assume 60% of
breaks get a proposal (P3 target) and the rest stay manual.

**Net time per break**

| | Baseline 22 min (elapsed, S) | Baseline 13.5 min (hands-on, S midpoint) |
|-|------------------------------|-------------------------------------------|
| Assisted break (review + approve) | 9 min (A) | 6 min (A) |
| Manual break | 22 min | 13.5 min |
| Weighted average | 0.6 × 9 + 0.4 × 22 = **14.2 min** | 0.6 × 6 + 0.4 × 13.5 = **9.0 min** |
| Saved per break | 7.8 min (**35%**) | 4.5 min (**33%**) |
| Saved per day (1,200 breaks) | 9,360 min = **156 h** | 5,400 min = **90 h** |
| vs P1 target (−40%) | Not met | Not met |

**Reading:** at 60% coverage, both baselines give about 33–35%. That is above the floor (−20%) but
below the target (−40%). **The lever is coverage (P3)**, and a lower review time once analysts trust
the drafts. Waiting on counterparties is not reduced by the copilot, which is why P1 counts hands-on
time only.

**Cost per break** (hands-on baseline 13.5 min; run cost ₹5 a break for all breaks, because triage
runs on every break)

| Loaded rate | Manual | With copilot | Saving |
|-------------|--------|--------------|--------|
| ₹12 a min (S, Head of Ops) | 13.5 × 12 = **₹162** | 9.0 × 12 + 5 = **₹113** | ₹49 (**30%**) |
| ₹20 a min (A, deck example) | 13.5 × 20 = **₹270** | 9.0 × 20 + 5 = **₹185** | ₹85 (**31%**) |

At ₹12 a minute, ₹49 × 1,200 breaks is about **₹58,800 a day** (A). This feeds the ROI model (1.6)
once Finance confirms the rate.

---

## 7. How the metrics connect

Moving a quality metric does not move an outcome by itself. This is the chain we have to show:

```mermaid
flowchart LR
  Q1[Q1 Triage accuracy] --> P3[P3 Coverage]
  Q2[Q2 Correct SOP citation] --> Q3[Q3 Drafts approved without edits]
  Q4[Q4 Message rubric] --> Q3
  P3 --> P1[P1 Net minutes per break]
  Q3 --> P1
  P1 --> O2[O2 Cost per break]
  P1 --> O1[O1 Open after T+2]
  P2[P2 Escalation rate] --> P1
  G1[G1 Reversed approvals] -. must not rise .- Q3
  G2[G2 Required escalations caught] -. must stay 100% .- P2
  H[H1-H3 Hard gates] -. always hold .- O2
```

---

## 8. Traceability to what we heard

| Success words (discovery §5.5) | Who | Criteria |
|--------------------------------|-----|----------|
| "Fewer fails" | Head of Ops | O1 |
| "Halves the time per break" | Head of Ops | P1 (the stretch level is −55%; halving is between target and stretch) |
| "Lower cost per break" | Head of Ops | O2 |
| "Analysts would not touch routine breaks" | Head of Ops | P3, replacing "full automation" |
| "A draft I'd be happy to sign" | Ops lead | Q3, Q4 |
| "Cite the SOP" (conflicting SOPs) | Ops lead | Q2 |
| "My analysts decide" | Ops lead | H1 |
| "Four eyes" / "named approver" | Compliance | H1, G3 |
| "No full account number in a log" | Compliance | H2 |
| "Show me the audit trail working" | Compliance | G3 |
| "Data stays in the approved region" | Compliance | H3 |

---

## 9. Open items before sign-off

| # | Item | Owner | Blocks |
|---|------|-------|--------|
| 1 | Run the baseline check on ticket data: elapsed vs hands-on minutes (turns P1's S into M) | Our team (Platform + Builder) | P1, O2 levels |
| 2 | Confirm the loaded analyst rate (₹12 or ₹20 a minute) | Finance business partner | O2 |
| 3 | Pull 8 weeks of the ageing report | Settlement MI | O1 baseline |
| 4 | Can today's rework or reopen rate be measured? | Settlement MI | G1 baseline |
| 5 | Agree a pilot cohort (break types, analysts) and a comparison group | Head of Ops + ops lead | O1, P1, P2 method |
| 6 | Sign off the definitions (not the scores) | Head of Ops (outcome, ops), compliance (guardrails, gates) | Problem statement (1.5) |
