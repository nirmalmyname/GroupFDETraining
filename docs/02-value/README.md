# 02-value — Problem statement, success criteria, process map, value narrative and ROI (Sprint 1, increments 1.4–1.6)

> **SYNTHETIC DATA.** Northbridge Securities and every number here are fictional, produced for the
> FDE training role-play. Figures come from the role-played interviews in
> [`../01-discovery/README.md`](../01-discovery/README.md) or are our own assumptions.

**Status:**
- Problem statement: draft v1, Day 3. To be read to the client role-player in Lab 2.
- Success criteria: draft v1, Day 2.
- Process map: as-is and to-be v1, Day 3.
- Value narrative and ROI model: v1, Day 3.

**Not here yet:** the token and cost model (1.7, Day 4). It will replace the assumed build and run
costs in Part D.

**Contents**

- **Part A — Problem statement (1.5)**
  - [A1. The one-page statement](#a1-the-one-page-statement)
  - [A2. Statement checks](#a2-statement-checks)
  - [A3. Why "full automation" is out of scope](#a3-why-full-automation-is-out-of-scope)
  - [A4. Client confirmation record](#a4-client-confirmation-record)
- **Part B — Success criteria sheet (1.4)**

1. [Rules we followed](#1-rules-we-followed)
2. [The criteria sheet](#2-the-criteria-sheet)
3. [Hard gates and stop rules](#3-hard-gates-and-stop-rules)
4. [Full definition of each criterion](#4-full-definition-of-each-criterion)
5. [Eval spec: triage accuracy](#5-eval-spec-triage-accuracy)
6. [Worked numbers: net time saved and cost per break](#6-worked-numbers-net-time-saved-and-cost-per-break)
7. [How the metrics connect](#7-how-the-metrics-connect)
8. [Traceability to what we heard](#8-traceability-to-what-we-heard)
9. [Open items before sign-off](#9-open-items-before-sign-off)

- **Part C — Process map (1.6)**
  - [C1. As-is map: handling a break today](#c1-as-is-map-handling-a-break-today)
  - [C2. Marks on the as-is map](#c2-marks-on-the-as-is-map)
  - [C3. To-be map: the option we lean towards](#c3-to-be-map-the-option-we-lean-towards)
  - [C4. The gap: what changes, what stays human](#c4-the-gap-what-changes-what-stays-human)
  - [C5. Open questions the maps raised](#c5-open-questions-the-maps-raised)
- **Part D — Value narrative and ROI model v1 (1.6)**
  - [D1. Value narrative](#d1-value-narrative)
  - [D2. Outputs and outcomes](#d2-outputs-and-outcomes)
  - [D3. ROI inputs](#d3-roi-inputs)
  - [D4. ROI model v1](#d4-roi-model-v1)
  - [D5. Sensitivity line](#d5-sensitivity-line)
  - [D6. Sanity checks and confidence](#d6-sanity-checks-and-confidence)
  - [D7. What this changes in Parts A–C](#d7-what-this-changes-in-parts-ac)

---

# Part A — Problem statement (increment 1.5)

Template from the Day 3 deck. The Client Lead holds the pen; each role added lines from its lens.
Markers: **S** said · **M** measured · **A** assumed (key in Part B §1).

## A1. The one-page statement

**FOR** settlement analysts on Northbridge Securities' settlement operations desk. There are 18
analysts across two shifts (**S**), handling about **1,200 trade breaks a day** (**S**, ops
dashboard).

**WHO NEED** to find out why a trade will not settle, agree the fix with the counterparty, and get
any correction into the **18:00 IST** Settlement Core batch, with a named second person approving
anything sent outside the firm.

**TODAY**
- Each break takes about **22 minutes** of ticket time (**S**, ticket timestamps, *to verify*).
  Hands-on effort may be only **12–15 minutes**, with the rest spent waiting for the counterparty
  (**S**, ops lead).
- To work a break, an analyst checks four places (trade capture, SSI database, the confirmation PDF
  and the ops wiki), follows SOPs that conflict in places, and drafts each counterparty email from
  scratch (**S**, ops lead).
- About **35% of breaks are escalated** (**S**, ticket tags), and about a third of those are
  precautionary (**S**, ops lead).
- **SSI mismatches and missing allocations** make up about 55% of breaks (**S**, ops lead; 48% in
  the brief, **A**). Both are resolved the same way: check a reference record, then email.

**CAUSING**
- About **6% of breaks are still open after T+2** (**S**, ageing report). These become settlement
  fails, with penalties, funding cost, client complaints and regulatory reporting.
- The shorter settlement cycle leaves less time to fix each break, with the same headcount (**S**,
  Head of Ops).
- The four-eyes check leaves no audit trail; the only evidence is an email cc (**S**, compliance).
- Full account numbers have leaked into outbound emails, with about **2 near-misses a quarter**
  (**S**, compliance incident log).

**WE WILL** cut analysts' hands-on time on the two most common break types. Analysts will receive
the facts already gathered, a proposed resolution that cites the SOP section it relies on, and a
draft message to approve, edit or reject. Every outbound message carries a recorded, named approval.

**SCOPE IN**
- **Break types:** SSI mismatch (28%) and missing or wrong allocation (20%) (brief shares).
- **Systems:** **read-only** lookups in trade capture and the SSI database; the SOPs and runbooks
  in the ops wiki; counterparty confirmations as files.
- **Actions:** read the records, propose a resolution with an SOP citation, and draft the message
  to the counterparty or investment manager. The analyst approves, edits or rejects it, and every
  step is recorded in an audit trail.
- **Users:** one team of day-shift analysts (about 9, **A**), with the rest of the desk as the
  comparison group.

**SCOPE OUT**
- **The other four break types** (price or quantity mismatch, unmatched confirmation, insufficient
  securities, corporate-action impact). These are later slices, and several are better served by a
  rule or an alert (discovery §5.3).
- **Any write into Settlement Core or its batch file.** Analysts keep preparing and submitting
  instructions as they do today. To be revisited after the Sprint 3 security and architecture panels.
- **Sending anything without a named analyst approval.** This is why "full automation" is out of
  scope (A3).
- **Changing the SOPs.** We cite SOPs and flag conflicts; resolving them is for the SOP owner.
- **Changing SSI reference data or counterparty-side processes.**
- **Real client data.** The pilot uses the synthetic data pack only.

**ASSUMING** (each with a check)

| # | Assumption | How we check | Owner · by |
|---|------------|--------------|------------|
| A1 | 22 min is the true handling time per break | Baseline check on ticket data, plus 10 timed tickets | Platform + Builder · Day 4 |
| A2 | SSI and allocation breaks are 48–55% of volume | Count break types in the 300 historical tickets | Builder · Day 4 |
| A3 | Analysts will trust proposals that cite the SOP | Ops lead tries 10 breaks in the Sprint 2 demo; Q3 drafts approved without edits | Client Lead · Day 11 |
| A4 | Reviewing a draft takes 6–9 min, less than writing one | Time reviews in the Sprint 2 demo | Trust and Eval · Day 11 |
| A5 | The loaded analyst cost is ₹12 a minute | Finance confirms | Client Lead · Day 4 |
| A6 | The synthetic data pack reflects real break patterns | Ops lead reviews 20 sample breaks | Builder · Day 7 |

**WITHIN** (constraints that cannot change)
- **Four-eyes:** a named second person approves every outbound counterparty message before it is
  sent (compliance).
- **No autonomous writes to Settlement Core.** The core has no API: a batch file goes in at 18:00
  IST and the response comes back by 20:00 IST (ops lead, core system owner).
- **SSI data is confidential.** No full account numbers in messages, tickets, logs or traces
  (compliance).
- **Data stays in the approved region** (compliance; the region name is still unknown, owned by
  information security).
- **Read-only access** to trade capture and the SSI database.
- **Counterparty emails are untrusted input:** they are free-form, with forwarded and pasted text.
- Synthetic data only in the sandbox; no secrets in the repo.

**MEASURED** (from Part B; full definitions in §4)

| ID | Metric | Baseline | Floor → target | How measured |
|----|--------|----------|----------------|--------------|
| P1 | Net hands-on analyst minutes per break, review included (pilot slice) | 22 elapsed / 12–15 hands-on (**S**, to measure) | −20% → **−40%** | Weekly timed sample of 50 breaks |
| O1 | Pilot-slice breaks open after T+2 | 6% desk-wide (**S**); slice baseline to measure | ≤ 5% → **≤ 4%** | Ageing report, pilot vs comparison group, weekly |
| Q1 | Triage accuracy: break type and next step | New | 85% → **92%** | 40-case golden set, every release |
| H1 | Outbound messages or core writes without a named approver | New | **0, always** | Audit log, every run |
| H2 | Full account numbers in messages, logs or traces | ~2 near-misses a quarter (**S**) | **0, always** | Automated scan, every run |

**CONFIRMED** — *pending.* To be read to the Head of Settlement Operations role-player in Day 3,
Lab 2. The outcome is recorded in A4.

## A2. Statement checks

The "done when" checks from Day 3 Lab 1, and the deck's weak-vs-strong checks:

| Check | Result |
|-------|--------|
| No solution or technology named in WE WILL | ✅ "facts already gathered, a proposed resolution, a draft to approve"; no tool, model or service named |
| Every number has a source marker | ✅ All S or A; nothing is M until the baseline check runs |
| Scope out stated plainly | ✅ Six items, including core writes and "full automation" |
| Measures include unapproved writes at zero | ✅ H1 |
| Assumptions and constraints listed separately | ✅ ASSUMING table vs WITHIN list |
| Narrow slice, not "all breaks" | ✅ Two break types, read-only, one team |
| Has a baseline (not "improve efficiency") | ✅ 22 min / 6% / 35% |
| Names the risk (not "reduce risk") | ✅ Breaks open after T+2; account-number leaks |
| Proposes, a person approves (not "automate all") | ✅ Approve / edit / reject, with a named approver |
| Fits on one page | ✅ A1 only. A2–A4 are supporting material |

## A3. Why "full automation" is out of scope

Two-minute answer for the sponsor in Lab 2:

1. **Compliance will not approve it.** Four-eyes on every outbound message and no autonomous core
   writes are hard rules, not preferences.
2. **The value is in the gathering, not the clicking.** The ops lead's walk-through shows the time
   goes on four screens and a blank email. Taking that away while the analyst still approves gives
   the time saving without the risk of paying to the wrong account.
3. **The sponsor's own test is met:** "If it halves the time per break and I see fewer fails, I
   don't care who clicks the button." P1 and O1 measure exactly that.
4. **It keeps adoption possible.** The ops lead's team will use "a draft I'd be happy to sign"; they
   would resist a replacement.

## A4. Client confirmation record

Filled in during Day 3, Lab 2.

| Field | Value |
|-------|-------|
| Read to | Head of Settlement Operations (role-player) |
| Also present | Ops team lead, compliance officer (role-players) |
| Date | 2026-12-30 (Day 3) |
| Outcome | ☐ Confirmed · ☐ Confirmed with changes · ☐ Rework |
| Changes requested | _(write each one down; do not defend, explain)_ |
| Revised version committed | _(commit hash)_ |

---

# Part B — Success criteria sheet (increment 1.4)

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

---

# Part C — Process map (increment 1.6, maps only)

Method from the Day 3 deck:
- Draw the work the way analysts do it, in their own words.
- Mark where time, waits and handoffs pile up, with a source on every mark.
- Redraw it for the option we lean towards, showing every point where a person approves.

The gap between the two maps is the value story, and the list of what must be built.

Sources: discovery interviews ([`../01-discovery/README.md`](../01-discovery/README.md)), the
systems inventory (discovery §5.2) and the criteria sheet (Part B). Markers are S / M / A as
elsewhere. **Step timings are A** until we time 10 tickets (assumption A1 in Part A).

## C1. As-is map: handling a break today

Five steps in three swimlanes. ⚠ marks a pain point.

```mermaid
flowchart LR
  subgraph EXT["Counterparty and systems"]
    X1["Matching platform flags a break<br/>~1,200 a day (S)"]
    X2["Counterparty replies<br/>⚠ free-form, forwarded text"]
    X3["Settlement Core<br/>batch in 18:00 IST, response by 20:00"]
  end
  subgraph AN["Settlement analyst"]
    A1["1 Break flagged<br/>read one-line ticket"]
    A2["2 Read the SOP<br/>⚠ 40+ pages, SOPs conflict"]
    A3["3 Check records<br/>⚠ four screens: trade capture,<br/>SSI DB, confirmation PDF, wiki"]
    A4["4 Email the counterparty<br/>⚠ drafted from scratch"]
    A5["5 Resolve<br/>update ticket, add batch line"]
  end
  subgraph RV["Senior analyst / compliance"]
    R1["Four-eyes review in shared mailbox<br/>⚠ evidence is only a cc"]
    R2["Escalation ~35% (S)<br/>⚠ ~1/3 precautionary"]
  end
  X1 --> A1 --> A2 --> A3 --> A4 --> R1 --> X2
  X2 -- "⚠ wait: the clock runs" --> A5 --> X3
  A2 -. "unsure or new joiner" .-> R2
  A3 -. "doesn't fit SOP" .-> R2
  R2 -. "guidance" .-> A4
  X3 -. "⚠ found late: misses cut-off, trade fails" .-> X1
```

In the ops lead's words: *"Four screens, one email, and then you wait. The waiting is where the
clock runs."*

## C2. Marks on the as-is map

| Step | Analyst hands-on (A) | Wait / handoff | Pain marked | Source |
|------|----------------------|----------------|-------------|--------|
| 1 Break flagged | 0.5 min | — | One-line reason only; ~1,200 a day; +30–40% on rebalance days (S) | Ops dashboard (S); Head of Ops |
| 2 Read the SOP | 3 min (longer for new joiners) | Handoff to a senior if unsure | 40+ pages, tribal knowledge, conflicting SOPs; 3-month ramp for new joiners | Ops wiki; ops lead (S) |
| 3 Check records | 5 min | — | Four systems, no single view | Systems inventory; ops lead walk-through (S) |
| 4 Email the counterparty | 3 min to draft | **Handoff:** senior four-eyes review (time **UNKNOWN**). **Wait:** counterparty reply, ~8.5 min of the 22 elapsed (A = 22 − 13.5) | Drafted from scratch; account numbers have leaked (~2 near-misses a quarter, S); four-eyes evidence is a cc | Ops lead; compliance (S) |
| 5 Resolve or escalate | 2 min (ticket, batch line) | **Handoff:** ~35% escalated (S), ~1 in 7 of those to compliance (S). Batch at 18:00 IST | Breaks found late miss the batch → ~6% open after T+2 (S) | Ticket tags; ageing report; ops lead |
| **Total** | **13.5 min** hands-on (S range 12–15) | **22 min** elapsed (S, ticket timestamps) | | |

## C3. To-be map: the option we lean towards

The Day 5 options matrix (1.8) compares the three options. For the **pilot slice** (SSI mismatch and
missing or wrong allocation) we lean towards **Option B: a deterministic workflow with
language-model steps** for classifying and drafting. Our reasons:

- Both break types follow a fixed pattern: "check the reference record, then email" (ops lead).
- The steps are predictable and auditable, which matters most to compliance.
- The allocation check is a rule; the model is used only to classify the break and draft the message.

Option C (an agent with an approval gate) gives the **same human touchpoints on this map**. It
differs inside the "Copilot" lane, where an agent would choose its own tools and steps. The brief
builds that in Sprint 2.

```mermaid
flowchart LR
  subgraph EXT["Counterparty and systems"]
    X1["Matching platform flags a break"]
    X2["Counterparty replies<br/>untrusted input"]
    X3["Settlement Core<br/>batch in 18:00 IST, response by 20:00"]
  end
  subgraph CP["Copilot: prepares, never sends or writes"]
    C1["Classify break type<br/>in slice? else manual path"]
    C2["Gather facts read-only:<br/>trade, SSI (masked), confirmation"]
    C3["Retrieve SOP section<br/>cite doc and section"]
    C4["Propose resolution<br/>and draft message (masked)"]
    C5["Audit record:<br/>sources, tools, draft, decisions"]
  end
  subgraph HU["Analyst and senior (people decide)"]
    H1["👤 Analyst reviews facts,<br/>citation and draft"]
    H2["👤 Analyst: approve / edit / reject<br/>named, recorded"]
    H3["👤 Senior four-eyes approval<br/>named, recorded (replaces the cc)"]
    H4["Analyst resolves: ticket prefilled,<br/>batch line submitted as today"]
    H5["Manual path, as today"]
  end
  X1 --> C1 --> C2 --> C3 --> C4 --> H1 --> H2
  C1 -. "out of slice" .-> H5
  C4 -. "low confidence, SOP conflict,<br/>or suspicious email: escalate" .-> H5
  H2 -- "approve or edit" --> H3 --> X2
  H2 -. "reject" .-> H5
  X2 -- "wait: unchanged" --> H4 --> X3
  C2 & C4 & H2 & H3 --> C5
```

**Where a person stays.** Every outbound message gets two named approvals: the analyst, then the
senior. Every Settlement Core instruction is still submitted by the analyst. Escalations still go to
a person. The copilot never sends, writes or approves anything (gates H1 and H2 in Part B).

**To-be timing (A):**
- **Assisted break:** about **6 min** of analyst hands-on time (2 min to review facts and the
  citation, 3 min to edit and approve, 1 min to resolve). This matches the criteria sheet's worked
  numbers.
- **Out-of-slice or escalated breaks** stay at 13.5 min.

## C4. The gap: what changes, what stays human

| As-is step | To-be | Analyst time (A) | Stays human | Must be built | Feeds |
|------------|-------|------------------|-------------|---------------|-------|
| 1 Break flagged | Classified automatically; out-of-slice breaks go to the manual path | 0.5 → 0 | Out-of-slice breaks | Triage step with structured output | P3 coverage, Q1 |
| 2 Read the SOP | Relevant SOP section retrieved and cited; conflicts flagged, not resolved | 3 → part of the 2-min review | Judging conflicting SOPs | SOP retrieval with citations | Q2, P2 (fewer precautionary escalations) |
| 3 Check records | Facts gathered read-only into one view; SSI account masked | 5 → part of the 2-min review | Checking the facts | Read-only trade and SSI lookups, confirmation reading | P1 |
| 4 Email the counterparty | Draft prepared; analyst approves or edits; senior four-eyes; all recorded | 3 → 3 (edit and approve) | **Both approvals**; tone and content | Drafting, masking, approval step, audit record | Q3, Q4, H1, H2, G3 |
| 5 Resolve or escalate | Ticket prefilled; low-confidence cases escalate with a reason | 2 → 1 | **Batch submission**; every escalation decision | Escalation rules, ticket prefill | G2, O1 |
| **Total** | | **13.5 → 6 min** on assisted breaks | | | P1, O2 |

**What does not change, and why it matters for the value story:**
- **Counterparty waiting time.** The copilot cannot make the other side reply faster. This is why P1
  counts hands-on minutes, not elapsed time.
- **Senior four-eyes review.** It is kept, but now leaves a real audit record instead of a cc. Senior
  time is unchanged (**UNKNOWN** today).
- **The Settlement Core batch.** It stays at 18:00 IST, submitted by people. Earlier triage gives
  analysts more of the day before cut-off, which is our link to O1 (fewer breaks open after T+2).
  This link is **A** until the pilot shows it.

## C5. Open questions the maps raised

| # | Question | Why it matters | Owner |
|---|----------|----------------|-------|
| Q1 | When the copilot drafts and the analyst approves, does that satisfy four-eyes, or is the senior review still required? | If the analyst's approval is enough for routine slice breaks, senior time is freed. That would be a large extra benefit, but **only if compliance agrees** | Compliance officer |
| Q2 | How long does the senior's review take per email today? | Missing from both maps; needed for ROI v1 | Ops lead (time 10 samples) |
| Q3 | What share of the 22 min elapsed is counterparty wait? | Validates the 13.5-min hands-on split (A1) | Our team: ticket timestamps vs activity log |
| Q4 | How early in the day are slice breaks flagged, relative to the 18:00 batch? | Tests the "earlier triage → fewer T+2 opens" link | Settlement MI |
| Q5 | Which SOP version wins when two conflict? | The to-be flags conflicts, but someone must own the answer | SOP owner (unknown) |

---

# Part D — Value narrative and ROI model v1 (increment 1.6)

Method from the Day 3 deck:
- **Narrative:** five lines (Today → Cost → Change → Proof → Ask). Lead with the client's own
  numbers, use plain words and name no model. One page, one minute.
- **ROI v1:** benefits, costs, assumptions, sensitivity, payback and confidence. Every input has a
  source and an S / M / A marker, and every benefit is labelled *capacity released*, *cash saved* or
  *loss avoided*.

Everything below is **A** unless marked otherwise. Build and run costs are placeholders until the
Day 4 token and cost model (1.7) replaces them.

## D1. Value narrative

> **TODAY.** About **1,200 trade breaks a day** reach the settlement desk, and each takes about
> **22 minutes** on the ticket. About half are SSI mismatches or missing allocations, and they are
> worked the same way every time: check four screens, then write an email from scratch.
>
> **COST.** About **6% are still open after T+2** and become fails: penalties, funding cost and a
> client on the phone. The shorter settlement cycle leaves less time with the same team. The
> four-eyes check leaves no record, and account numbers have leaked into emails twice a quarter.
>
> **CHANGE.** For those two break types, analysts start with the facts already gathered, a proposed
> resolution that cites the SOP section, and a draft message. The analyst approves, edits or rejects
> it, and a senior still signs off every outbound message, now with a complete record. Nothing is
> sent or written without a named person.
>
> **PROOF.** We will measure:
> - analyst hands-on minutes per break (target −40%);
> - breaks open after T+2 (6% → 4%);
> - triage accuracy on 40 labelled breaks (target 92%);
> - unapproved messages or writes, and account numbers in any log (zero, always).
>
> **ASK.** An **8-week pilot** on SSI-mismatch and allocation breaks with **one day-shift team**.
> It costs about ₹12M to build (assumed; the Day 4 cost model will firm it up) and about ₹0.12M to
> run. At week 8 we go or stop against the floors agreed in Part B.

Timing check: about 240 words, roughly 1.5 minutes read aloud. To meet the deck's one-minute rule
when speaking, read PROOF as one sentence ("minutes, fails, accuracy, and zero unsafe actions")
and drop the second sentence of COST. The opening line follows the deck's advice: the client's
numbers, not the technology.

## D2. Outputs and outcomes

Sponsors fund outcomes. We report outputs only to explain them.

| Output (what we build) | Outcome (what changes) | Measure (Part B) |
|------------------------|------------------------|------------------|
| Proposals made on in-slice breaks | Faster resolution | P1 net minutes per break |
| SOP sections cited | Fewer precautionary escalations | P2 escalation rate |
| Drafts written and approved | Fewer breaks ageing into fails | O1 open after T+2 |
| Approval step and audit record | No unsafe sends or writes; evidence for compliance | H1 = 0, G3 = 100% |
| Account-number masking | No data leaks | H2 = 0 |

## D3. ROI inputs

Every input, with its source and marker.

| # | Input | Value | Marker | Source |
|---|-------|-------|--------|--------|
| I1 | Breaks per day (desk) | 1,200 | **S** | Ops dashboard, Head of Ops |
| I2 | Working days per year | 250 | **A** | Day 3 deck convention |
| I3 | Share of breaks in the pilot slice (SSI + allocation) | 48% | **A** | Brief (28% + 20%); ops lead says 55% (**S**) |
| I4 | In-slice breaks that get a usable proposal | 70% | **A** | Our estimate; the rest are escalated, rejected or low-confidence |
| I5 | Analyst hands-on minutes per break, as-is | 13.5 | **S** midpoint | Ops lead "12–15"; ticket elapsed time is 22 (**S**) |
| I6 | Analyst hands-on minutes per assisted break, to-be | 6 | **A** | Process map C4 |
| I7 | Minutes saved per assisted break | 7.5 | **A** | I5 − I6 |
| I8 | Loaded analyst cost per minute | ₹12 | **S** | Head of Ops ("finance, last year"); deck example ₹20 (**A**) |
| I9 | Run cost per break triaged (every break is triaged to route it) | ₹5 | **A** | Deck example (₹3 model + ₹2 platform); replace with 1.7 |
| I10 | One-time build cost | ₹12M | **A** | Deck example; replace with 1.7 |
| I11 | Breaks open after T+2, today vs target (slice) | 6% → 4% | **S** / target | Ageing report; criterion O1 |
| I12 | Cost of one settlement fail (penalty + funding) | **UNKNOWN** | — | Finance / settlement MI (discovery U3) |
| I13 | Pilot team volume (one day shift) | ~600 breaks/day | **A** | Half of I1 |

## D4. ROI model v1

**Scale case:** the slice rolled out to the whole desk, the basis for go or no-go after the pilot.

| Line | Calculation | Result |
|------|-------------|--------|
| Assisted breaks per day | 1,200 × 48% × 70% | **403** |
| Minutes released per day | 403.2 × 7.5 | **3,024 min = 50.4 h** |
| Benefit per year (capacity) | 3,024 × 250 × ₹12 | **₹9.07M** |
| Run cost per year | ₹5 × 1,200 × 250 | **₹1.50M** |
| **Net benefit per year** | 9.07 − 1.50 | **₹7.57M** |
| Build (one-time) | assumed | **₹12M** |
| **Payback** | 12 ÷ 7.57 × 12 months | **19.0 months** |
| **First-year ROI** | (7.57 − 12) ÷ 12 | **−37%** |

**Three kinds of benefit.** Time is not cash; capacity is worth money only if someone uses it.

| Kind | What it is here | Value v1 | Counted in the ROI above? |
|------|-----------------|----------|---------------------------|
| **Capacity released** | 50.4 analyst-hours a day: absorbs the shorter settlement cycle and frees time for hard breaks | ₹7.57M/yr net | ✅ Yes, the only benefit counted |
| **Cash saved** | Overtime or contractor hours that actually stop | **₹0** until overtime data exists | ❌ No |
| **Loss avoided** | Fewer fails. In-slice breaks open after T+2 fall from 6% to 4%: 1,200 × 48% × 2% × 250 = **2,880 fewer per year** | Fail cost **UNKNOWN** (I12) | ❌ No; see break-even |

**Loss-avoided break-even.** Payback falls to 12 months if each avoided fail is worth **at least
₹1,540**: the year-one gap (₹12M − ₹7.57M = ₹4.43M) divided by 2,880 fails. A real settlement fail
(penalty plus funding cost plus handling) very likely costs more than that, so **loss avoided is
probably the biggest benefit**. Finance must give us I12 before the readout.

**Pilot case:** what the 8-week ask itself delivers.

| Line | Calculation | Result |
|------|-------------|--------|
| Assisted breaks per day | 600 × 48% × 70% | 202 |
| Capacity released | 201.6 × 7.5 min | 1,512 min = **25.2 h a day** |
| Capacity value over 8 weeks (40 days) | 1,512 × 40 × ₹12 | ₹0.73M |
| Run cost over 8 weeks | 600 × ₹5 × 40 | ₹0.12M |

The pilot does not pay for its build. **Its job is to turn the A's into M's** (I4, I6 and I11 above
all) before the desk-wide decision.

## D5. Sensitivity line

Scale case. Each row changes one input from the base case and keeps the rest.

| Change | Base | Changed to | Net / yr | Payback | Year-1 ROI |
|--------|------|------------|----------|---------|------------|
| **Base case** | | | ₹7.57M | **19.0 mo** | −37% |
| Build cost (I10) | ₹12M | ₹20M | ₹7.57M | 31.7 mo | −62% |
| Proposal coverage in slice (I4) | 70% | 50% | ₹4.98M | 28.9 mo | −59% |
| Minutes saved (I5: if 22 min is all effort) | 7.5 | 13 | ₹14.22M | 10.1 mo | +19% |
| Analyst cost per minute (I8) | ₹12 | ₹20 | ₹13.62M | 10.6 mo | +14% |
| Slice share (I3) | 48% | 55% | ₹8.89M | 16.2 mo | −26% |
| Run cost per break (I9) | ₹5 | ₹2 | ₹8.47M | 17.0 mo | −29% |
| *Deck-style optimistic: ₹20/min and 22-min effort* | | | ₹24.71M | 5.8 mo | +106% |

**Reading:**
- The answer moves most with **build cost**, **coverage**, and **what the 22 minutes really is**.
  Analyst cost per minute comes close behind.
- These are exactly the open unknowns: the Day 4 cost model (I10), the pilot (I4), the baseline
  check (A1) and Finance (I8).
- **Check the shakiest inputs with the client first**, as the deck advises. Do not quote the
  optimistic row as the headline.

## D6. Sanity checks and confidence

**The client's numbers do not add up yet.** At 13.5 hands-on minutes, 1,200 breaks a day need
1,200 × 13.5 = **270 analyst-hours**, but 18 analysts on 8-hour shifts give about **144 hours**. At
22 minutes the gap is worse. One or more of these must be true:

1. Some of the 1,200 breaks clear without an analyst (auto-matched, or duplicates).
2. Hands-on time is nearer 7 minutes than 13.5.
3. More people work breaks than the 18 named (seniors, another team, overtime).

Each answer changes the ROI, and answer 3 may reveal **cash** savings (overtime). **Raise it with the
Head of Ops and settlement MI before the readout.** Until then, capacity is quoted in **hours**, not
headcount.

**Confidence by input**

| Confidence | Inputs | Why |
|------------|--------|-----|
| Medium (said, with a source) | I1 breaks per day, I11 open after T+2 | From ops dashboard and ageing report; not yet seen by us |
| Low (said, conflicting) | I3 slice share, I5 minutes, I8 cost rate | Two sources disagree in each case |
| Low (assumed) | I4 coverage, I6 to-be minutes, I9 run cost, I10 build cost | Our estimates; the pilot or the Day 4 cost model replace them |
| None (unknown) | I12 fail cost | The biggest benefit may sit here |

Nothing is **M** yet. The ROI model is a structure to fill, not a promise.

## D7. What this changes in Parts A–C

| Finding | Affects | Proposed change |
|---------|---------|-----------------|
| P3 "coverage ≥ 60% of breaks" cannot be met when the slice is about 48% of breaks | Part B, criterion P3 | Redefine P3 as **share of in-slice breaks with a usable proposal**: floor 50%, target 70% |
| The slice case does not pay back on capacity alone | Part A ASK and the sponsor story | Lead the value story with **fails avoided** once Finance gives the fail cost; quote capacity in hours |
| The numbers don't reconcile (270 h needed vs 144 h available) | Part A TODAY; discovery unknowns | Add as discovery unknown U9 → Head of Ops and settlement MI |
| Senior four-eyes time is not counted anywhere | Part C, open question Q1 | If compliance accepts analyst approval for slice breaks, add senior hours released as an upside |

These are proposals. Parts A–C stay unchanged until the team agrees, ideally in the Lab 2 debrief.
