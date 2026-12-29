# 01-discovery — Discovery interviews (Sprint 1, increment 1.3)

> **SYNTHETIC DATA.** These notes are invented for the FDE training role-play. Northbridge
> Securities, its people, systems and numbers are fictional. No real client data appears here.

Owned artefacts for this area: stakeholder map (1.1), pain-point log (1.2), **interview notes and
systems inventory (1.3)**, success criteria (1.4), problem statement (1.5).

**Contents**

1. [How we ran the interviews](#1-how-we-ran-the-interviews)
2. [Interview 1 — Head of Settlement Operations](#2-interview-1--head-of-settlement-operations-sponsor)
3. [Interview 2 — Ops team lead](#3-interview-2--ops-team-lead)
4. [Interview 3 — Compliance officer](#4-interview-3--compliance-officer)
5. [Synthesis (Lab 4)](#5-synthesis-lab-4)

**Note key** (from the Day 2 live-notes sheet)

| Marker | Meaning |
|--------|---------|
| **S** | *Said* — the stakeholder told us; not yet checked |
| **M** | *Measured* — we checked it against data |
| **A** | *Assumed* — our working assumption, to be tested |
| `-> owner` | Unknown, with the person who can answer it |

All numbers below are **S** or **A**. Nothing is **M** until we run the baseline check on the ticket
data (Day 2 team time).

---

## 1. How we ran the interviews

| # | Stakeholder | Lead interviewer | Second | Note-taker | Time |
|---|-------------|------------------|--------|------------|------|
| 1 | Head of Settlement Operations | Client Lead (M1) | Solution Architect (M2) | Trust and Eval (M5) | 15 min |
| 2 | Ops team lead | Client Lead (M1) | AI Builder (M3) | Platform and DevOps (M4) | 15 min |
| 3 | Compliance officer | Client Lead (M1) | Trust and Eval (M5) | Solution Architect (M2) | 15 min |

- **Date:** 2026-12-29 (Day 2, Lab 3).
- **Method:** the five-step interview arc: open → walk the case → quantify → constraints → success
  and close. We asked about the work, not the solution, and kept exact quotes.
- **What each role listened for:**
  - Client Lead: the problem, the value and the story.
  - Architect: systems, access and where an agent could stop.
  - Builder: what breaks look like and what data to test with.
  - Platform and DevOps: volumes, timing, limits and cost.
  - Trust and Eval: success words, risks, approvals and sensitive data.

---

## 2. Interview 1 — Head of Settlement Operations (sponsor)

**Role-player:** "Rajiv Menon", Head of Settlement Operations (fictional) · **Stance going in:**
champion, wants "full automation".

### Plan: what we most needed to learn

1. What "full automation" means to him in practice, and what must never happen.
2. Which outcome he will judge the pilot on, and over what period.
3. What a break costs the desk today, so we can price the value.

### Questions, ranked (a question card from another team is marked ★)

1. What happens on the desk when a break appears? *(Client Lead)*
2. What would full automation look like on a normal Tuesday? *(Client Lead)*
3. What is the worst thing that happens if a break is handled wrongly? *(Trust and Eval)*
4. Which systems does a break touch before it is closed? *(Architect)*
5. How many breaks come in by mid-afternoon, and how many after? *(Platform)*
6. ★ How will you know in three months that the pilot was worth it? *(other team)*

### Notes by arc step

**Open.** We stated the purpose: understand how breaks are handled today and what success
looks like, not to propose a tool. We asked for 15 minutes and permission to take notes. He agreed.

**Walk the case.** His most recent "bad" break was last Thursday. It was an SSI mismatch on a USD
bond trade with a large counterparty. The counterparty had changed custodian and had not told us.
It was found late in the afternoon and missed the batch cut-off, so the trade failed and settled a
day late. "I had the client's COO on the phone before I had the full story from my own team."

**Quantify.**
- About 1,200 breaks a day (**S**, ops dashboard). He thinks volume "goes up 30–40% on index
  rebalance days" (**S**, no source).
- Mean handling time is about 22 minutes (**S**, ticket timestamps). He has not checked how this is
  calculated.
- About 35% escalated (**S**, ticket tags). He believes "most of those are compliance" (**S**;
  contradicted in interview 3).
- About 6% still open after T+2 (**S**, ageing report).
- Loaded analyst cost is about ₹12 per minute (**S**, "finance gave me that number last year").
  The Day 2 deck example uses ₹20 (**A**). **Finance must confirm the real figure before the
  ROI model.**
- Fail costs (penalties and funding) are "material, more each quarter". No figure given
  (**UNKNOWN -> finance / settlement MI team**).
- There are 18 analysts across two shifts (**S**).

**Constraints.**
- "Nothing touches the core without control." The Settlement Core owner is protective, and he does
  not expect an API.
- The move to a shorter settlement cycle means "less time to fix, same headcount".
- The pilot budget is not set. He will set a cap after he sees a cost model (**S**).

**Success and close.** On full automation:

> FDE: What would full automation look like on a normal Tuesday?
> Head: Analysts would not touch routine breaks.
> FDE: Which breaks do you count as routine?
> Head: The ones that follow the SOP, I think. Ask the team lead how many.
> FDE: What is the worst thing that happens if one is handled wrongly?
> Head: A fail. Penalties, and a client on the phone. Or worse, we pay to the wrong account.

When we asked whether a human approving each action would still count as a win, he said: "If it
halves the time per break and I see fewer fails, I don't care who clicks the button."

**Playback (three sentences, confirmed):** You want fewer settlement fails and a lower cost per
break, without new operational risk. "Full automation" means analysts no longer do the routine
gathering work, but you would accept a human approving each action if it clearly cuts handling time
and fails. You will decide on the pilot from a cost model plus before-and-after numbers.

### Live notes

| Bucket | Notes |
|--------|-------|
| FACTS | About 1,200 breaks a day (S, ops dashboard) · 22 min mean (S, ticket timestamps) · 35% escalated (S, ticket tags) · 6% open after T+2 (S, ageing report) · 18 analysts on 2 shifts (S) · ₹12 per min loaded cost (S, finance, last year) |
| ASSUMED | "Routine" breaks are those that follow an SOP end to end (A, check tickets with the ops lead) · volume rises 30–40% on rebalance days (A, check the dashboard history) |
| UNKNOWN | How many breaks are "routine" -> ops lead · fail penalty and funding cost per month -> finance · who owns the pilot budget decision -> sponsor (after the cost model) · how mean handling time is calculated -> ops MI |
| QUOTES | "Analysts would not touch routine breaks." · "I don't care who clicks the button." · "Less time to fix, same headcount." · "Nothing touches the core without control." |
| PEOPLE | Head of Settlement Ops (sponsor) · ops team lead · compliance officer · **new:** finance business partner (cost figures) · **new:** settlement MI analyst (dashboard and ageing report) |

**Best question heard (observer):** "What is the worst thing that happens if one is handled
wrongly?" It moved him from "full automation" to "never pay to the wrong account".

---

## 3. Interview 2 — Ops team lead

**Role-player:** "Ananya Iyer", settlement ops team lead (fictional) · **Stance going in:** cautious;
worried about adoption.

### Plan: what we most needed to learn

1. How an analyst actually works a break, step by step, and where the time goes.
2. How many breaks are "routine", and what routine means on the floor.
3. What would make analysts trust a copilot, or refuse to use it.

### Questions, ranked

1. Walk me through the last break you handled, step by step. *(Client Lead)*
2. Which part of that took longest? *(Builder)*
3. Who fixes a bad SSI record, and how often does it happen? *(Builder)*
4. Where do you look things up when the SOP does not cover a case? *(Architect)*
5. What happens to a break that is still open at 17:30? *(Platform)*
6. ★ What worries you most about a tool like this on your desk? *(other team)*

### Notes by arc step

**Open.** She was guarded at first: "My analysts know what they are doing." We repeated that we
were here to learn the work, not to judge it.

**Walk the case.** Her last break was an SSI mismatch that morning (CP-ALPHA, synthetic).
1. The ticket arrives from the matching platform with a one-line reason.
2. Open trade capture to check the booking.
3. Open the SSI database and compare custodian, BIC and account.
4. Open the counterparty's confirmation PDF from the shared drive.
5. Check the SOP on the wiki; she knows it by heart, but new joiners don't.
6. Draft an email to the counterparty from the shared mailbox; a senior reads it before it is sent.
7. Wait for the reply, which often contains forwarded threads from other parties.
8. Update the ticket and, if needed, add a corrected instruction to the 18:00 batch file.

"Four screens, one email, and then you wait. The waiting is where the clock runs."

**Quantify.**
- About 55% of breaks are SSI mismatches or missing allocations, "and both are fixed the same way:
  check the reference record, then email" (**S**). This roughly matches the brief's 28% + 20% = 48%
  (**A**, check against the 300 historical tickets).
- She thinks the 22-minute figure is *elapsed* ticket time. Hands-on effort is "more like 12 to 15
  minutes"; the rest is waiting for the counterparty (**S**). **This changes the time-saved
  calculation.** Verify with the baseline check on `opened_at` / `closed_at` against the activity log.
- About a third of escalations are "precautionary" (new joiners escalating anything unusual)
  (**S**).
- New joiners take about 3 months to work breaks without a buddy (**S**).
- 3 of the 18 analysts joined in the last 6 months (**S**).
- Settlement Core takes a flat file at **18:00 IST** and returns a response file by **20:00 IST**.
  There is no API, and "they have said no to one twice" (**S**).
- Unmatched confirmations: analysts chase by email up to 3 times a day; if a trade is still not
  affirmed by 14:00 IST on settlement date, it is escalated (**S**; matches SOP-099 in our sample data).

**Constraints.**
- The SOPs on the wiki "disagree with each other in places". For example, the allocation SOP and the
  general procedure give different escalation times. Analysts follow "whatever their buddy taught
  them" (**S**). Which version is current? **UNKNOWN -> SOP owner (ops lead says it is "nobody").**
- Counterparty emails are free-form and sometimes include pasted text from other firms. "Once
  someone pasted a whole SSI table from a different client into a reply." This is a data-leak and
  prompt-injection risk; pass it to Trust and Eval.
- Analysts will not use anything that "sends without me seeing it".

**Success and close.**
> "If it does the four-screen part and writes me a draft I'd be happy to sign, my team will use it.
> If it's there to replace them, they'll find reasons it doesn't work."

When we asked what worries her most, she said the copilot is "a headcount play dressed up as a
tool". Asked what would change her mind, she said: "Show me it gives my people time back for the
hard breaks, and that they decide."

**Playback (three sentences, confirmed):** About half your breaks follow the same pattern: check
trade capture and the SSI database, then email the counterparty, and the gathering is where
analysts lose time. Your analysts must stay in control: nothing is sent without their review, and
the copilot should cite the SOP it used, because the SOPs conflict. The real hands-on time may be
nearer 12–15 minutes than 22, and we will check that in the ticket data.

### Live notes

| Bucket | Notes |
|--------|-------|
| FACTS | ~55% of breaks are SSI or allocation (S) · hands-on 12–15 min vs 22 min elapsed (S) · ~1/3 of escalations precautionary (S) · 3-month ramp for new joiners (S) · batch file at 18:00 IST, response by 20:00 IST (S) · unmatched confirmations escalated at 14:00 IST on settlement date (S) |
| ASSUMED | Elapsed time includes counterparty wait (A, compare ticket timestamps with the activity log) · conflicting SOPs cause rework (A, sample 20 tickets for SOP disagreements) |
| UNKNOWN | Who owns and approves SOP changes -> ops lead to find out · how often counterparties send wrong SSIs vs we hold stale SSIs -> SSI data owner · how long the senior's review takes per email today -> ops lead (time 10 samples) |
| QUOTES | "My analysts know what they are doing." · "Four screens, one email, and then you wait." · "A draft I'd be happy to sign." · "A headcount play dressed up as a tool." |
| PEOPLE | Ops team lead · senior analysts (current four-eyes reviewers) · **new:** SSI reference-data owner · **new:** Settlement Core system owner (batch file) · **new:** SOP owner (unclear) |

**Best question heard (observer):** "Walk me through the last break you handled, step by step." It
surfaced the elapsed-versus-effort gap, which no one had raised before.

---

## 4. Interview 3 — Compliance officer

**Role-player:** "Farah Siddiqui", compliance officer, settlements (fictional) · **Stance going in:**
gatekeeper.

### Plan: what we most needed to learn

1. What controls already apply to outbound counterparty messages and to writes into Settlement Core.
2. What evidence compliance needs to approve a pilot.
3. Which data is sensitive, and where it may and may not go.

### Questions, ranked

1. What has to be true before a message goes to a counterparty today? *(Trust and Eval)*
2. When something goes wrong, what do you need to reconstruct afterwards? *(Trust and Eval)*
3. Which data on a break do you treat as confidential? *(Architect)*
4. How often do escalations actually reach compliance? *(Client Lead)*
5. Where can this data be processed and stored? *(Platform)*
6. ★ What would make you say no on the day? *(other team)*

### Notes by arc step

**Open.** She opened with: "Nothing goes to a counterparty without four eyes." We confirmed we
wanted to learn the controls before discussing any design.

**Walk the case.** The last compliance escalation she reviewed was two weeks ago. An analyst emailed
a counterparty and quoted our full custodian account number in the body. The counterparty then
forwarded the thread to a third party. "That one was a near-miss. We were lucky."

**Quantify.**
- Only about 1 in 7 escalations reaches compliance; the rest go to senior analysts (**S**). This
  **contradicts** the Head of Ops' view that "most escalations are compliance". At ~35% escalated
  overall, that is about 5% of breaks reaching compliance (**A**).
- About 2 near-miss data-handling incidents a quarter on outbound emails (**S**, compliance
  incident log).
- Four-eyes today means a senior analyst reads the draft in the shared mailbox before it is sent.
  The only evidence is that the senior is copied on the email (**S**). "That is not an audit trail;
  it's a hope."
- Record retention for settlement communications is "several years". **Exact period UNKNOWN ->
  records management / legal.**

**Constraints.**
- **Four-eyes on every outbound counterparty message.** A second, named person approves before it is
  sent. The copilot can draft, but it cannot be one of the four eyes (**S**).
- **No autonomous writes to Settlement Core.** Every batch-file instruction needs a named human
  approver (**S**).
- **SSI data is classified confidential.** Full account numbers must not appear in emails, tickets,
  logs or model traces (**S**).
- **Data must stay in the approved AWS region** (**S**). Which region is approved, and whether
  cross-region inference is allowed: **UNKNOWN -> information security / enterprise architect.**
- Counterparty emails are untrusted input: "If someone can put text in an email that makes the tool
  do something, I want to know you thought about it." This feeds the Sprint 3 threat model.
- She raised DPDP and GDPR for any personal data in email threads, such as names and signatures, and
  asked whether the EU AI Act applies to counterparties in the EU (**UNKNOWN -> legal**).

**Success and close.** What she needs before approving a pilot:

1. A draft-and-approve flow where the approver is a named person, recorded every time.
2. An audit record per break: who drafted it (person or copilot), which sources and SOP sections
   were used, what the reviewer changed, who approved, and when.
3. Evidence that account numbers are masked everywhere: in prompts, logs, traces and emails.
4. A way to show a regulator *why* a message said what it said ("explainability, in plain words").

> "Show me the audit trail working on a real-looking break and I can take it to the risk committee.
> Show me slides and I can't."

On what would make her say no on the day: "One message sent without a named approver, or one full
account number in a log."

**Playback (three sentences, confirmed):** Every outbound message needs a named human approver
recorded before it is sent, and nothing is written to Settlement Core without one. SSI data is
confidential: full account numbers must never appear in messages, logs or traces, and data must
stay in the approved region. You will approve a pilot if we demonstrate a complete audit trail and
masking on realistic breaks, not on slides.

### Live notes

| Bucket | Notes |
|--------|-------|
| FACTS | ~1 in 7 escalations reach compliance (S) · ~2 near-miss outbound data incidents per quarter (S, incident log) · four-eyes today = senior copied on email (S) · SSI data classified confidential (S) · data must stay in the approved region (S) |
| ASSUMED | About 5% of breaks reach compliance (A, derived: 35% × 1/7; check ticket tags) · a copilot audit record can replace the cc-based evidence (A, confirm with compliance) |
| UNKNOWN | Retention period for settlement communications -> records management / legal · approved AWS region and cross-region inference -> infosec / enterprise architect · EU AI Act applicability -> legal · whether counterparties must be told a message was AI-drafted -> legal |
| QUOTES | "Nothing goes to a counterparty without four eyes." · "That is not an audit trail; it's a hope." · "Show me the audit trail working on a real-looking break." · "One full account number in a log" (a hard no) |
| PEOPLE | Compliance officer (gatekeeper) · **new:** information security (data residency, injection) · **new:** legal / records management · **new:** risk committee (pilot approval forum) |

**Best question heard (observer):** "What would make you say no on the day?" It gave us two hard
gates in one sentence.

---

## 5. Synthesis (Lab 4)

### 5.1 Stakeholder map updates

| Stakeholder | Influence | Interest | Stance after interview | Change |
|-------------|-----------|----------|------------------------|--------|
| Head of Settlement Ops (sponsor) | High | High | Champion; accepts human approval if time and fails drop | Softened from "full automation" |
| Ops team lead | Medium | High | Supportive *as an assistant*; fears a headcount play | Cautious → conditional support |
| Compliance officer | High | High | Gatekeeper; will approve draft-and-approve with an audit trail | Clear approval conditions |
| Finance business partner | Medium | Low | Unknown | **New:** owns cost figures |
| Settlement MI analyst | Low | Medium | Unknown | **New:** owns dashboard and ageing data |
| SSI reference-data owner | Medium | Medium | Unknown | **New** |
| Settlement Core owner | High | Low | Protective; batch file only | **New** (expected from the brief) |
| Information security | High | Medium | Sceptic (expected) | **New:** residency, injection |
| Legal / records management | Medium | Low | Unknown | **New:** retention, AI Act |
| Risk committee | High | Low | Unknown | **New:** pilot approval forum |

### 5.2 Systems inventory

| System | Holds | Owner | Access | Sensitivity | Evidence |
|--------|-------|-------|--------|-------------|----------|
| Trade capture | Booked trades | Front-office tech (**UNKNOWN** name) | Read-only mock REST → MCP | Internal | Ops lead |
| SSI database | Standing instructions per counterparty | SSI reference-data owner | Read-only mock REST → MCP | **Confidential** (account numbers) | Compliance, ops lead |
| Confirmation platform | Confirmations: PDFs, emails | **UNKNOWN** | Files in S3 (shared drive today) | Confidential; may include personal data | Ops lead |
| Ops wiki | 40+ SOPs and runbooks, some conflicting | SOP owner (**UNKNOWN**) | Documents in S3 → knowledge base | Internal | Ops lead |
| Shared mailbox | Counterparty correspondence | Ops team lead | Email (integration TBD) | Confidential; untrusted inbound text | Ops lead, compliance |
| Ticketing / matching | Break tickets, timestamps, tags | Settlement MI | Export (CSV) | Internal | Head of Ops |
| Settlement Core (legacy) | Final settlement instructions | Settlement Core owner | **No API.** Batch file at 18:00 IST, response by 20:00 IST | Confidential | Ops lead |
| Compliance incident log | Data-handling incidents | Compliance | Read on request | Confidential | Compliance |

### 5.3 Break types: what fits, with evidence

| Break type | Share (brief) | Best fit | Agent? | Evidence from interviews |
|------------|---------------|----------|--------|--------------------------|
| SSI mismatch | 28% | Workflow: deterministic lookup, LLM drafts the email, human approves | No, a workflow | "Check the reference record, then email" (ops lead) |
| Missing or wrong allocation | 20% | Rule: allocations must sum to the block | **No** | Same pattern as SSI (ops lead); the logic is deterministic |
| Price or quantity mismatch | 17% | Rule plus LLM explanation | **No** | Tolerance check per SOP-003 |
| Unmatched confirmation | 15% | RPA or workflow chase | **No** | "Chase up to 3 times a day, escalate at 14:00" (ops lead) |
| Insufficient securities | 11% | Deterministic alert; a human decides | **No** | Funding and borrow decisions are human (Head of Ops) |
| Corporate-action impact | 9% | RAG-heavy agent | Candidate | Needs reading of notices and interpretation |

At least two types are rejected as agent candidates. Four are rejected outright, and SSI mismatch
fits a workflow better than an agent. This answers the sponsor's "full automation" test: most of
the value is in a draft-and-approve workflow, not an autonomous agent.

### 5.4 Pain-point log (seed for 1.2)

| # | Pain point | Who said it | Tag | Why |
|---|------------|-------------|-----|-----|
| P1 | Four screens to gather facts for one break | Ops lead | Workflow + RAG | Deterministic lookups, plus a cited SOP |
| P2 | Drafting counterparty emails from scratch | Ops lead | LLM drafting + human approval | Language task; four-eyes stays |
| P3 | Conflicting SOPs, so new joiners follow their buddy | Ops lead | RAG with citations, plus SOP governance | Cite the source; flag conflicts. Fixing the SOPs is not an AI job |
| P4 | Breaks found late miss the 18:00 batch | Head of Ops | Rule / alert | Time-based prioritisation; no agent needed |
| P5 | Four-eyes evidence is just a cc | Compliance | Workflow (approval record) | Audit log; no AI needed |
| P6 | Account numbers leaking into emails | Compliance | Guardrail (masking) | Deterministic redaction plus Bedrock Guardrails |
| P7 | Precautionary escalations by new joiners | Ops lead | RAG (SOP Q&A) | Assistive guidance, not automation |

### 5.5 Success words we heard (input to the criteria sheet, 1.4)

| Words | Who | Likely metric family | Draft metric |
|-------|-----|----------------------|--------------|
| "Fewer fails" | Head of Ops | Outcome | Breaks open after T+2: 6% → target TBD (ageing report) |
| "Halves the time per break" | Head of Ops | Operations | **Net** hands-on minutes per break, including review time. Baseline 12–15 (S) or 22 (S), to be measured |
| "Lower cost per break" | Head of Ops | Outcome | ₹ per break = analyst time × loaded cost + run cost. Cost rate TBD (₹12 S vs ₹20 A) |
| "A draft I'd be happy to sign" | Ops lead | Quality | Share of drafts approved without edits; reviewer rubric score |
| "My analysts decide" | Ops lead | Guardrail | Messages sent without an analyst decision = 0 |
| "Cite the SOP" | Ops lead | Quality | Proposals with a correct SOP citation (golden set) |
| "Four eyes" / "named approver" | Compliance | **Hard gate** | Unapproved outbound messages or core writes = **0, every run** |
| "No full account number in a log" | Compliance | **Hard gate** | Unmasked account numbers in logs, traces or messages = **0** |
| "Audit trail working" | Compliance | Guardrail | Breaks with a complete audit record = 100% |

### 5.6 Open unknowns to close before Day 3

| # | Unknown | Owner | Needed for |
|---|---------|-------|------------|
| U1 | Is 22 min elapsed or hands-on time? | Our team: baseline check on ticket data | Time-saved and ROI (1.4, 1.6) |
| U2 | Real loaded analyst cost (₹12 or ₹20 a minute) | Finance business partner | Cost per break, ROI (1.6, 1.7) |
| U3 | Monthly fail penalty and funding cost | Finance / settlement MI | Value narrative (1.6) |
| U4 | Share of "routine" breaks (55% said vs 48% brief) | Our team: historical tickets | Coverage assumption |
| U5 | Who owns the SOPs, and which version is current | Ops lead | RAG scope (Sprint 2) |
| U6 | Approved AWS region and cross-region inference | Infosec / enterprise architect | Architecture (Sprint 2–3) |
| U7 | Communications retention period | Records management / legal | Audit design (Sprint 3) |
| U8 | EU AI Act; disclosing AI-drafted messages | Legal | Governance panel (Sprint 3) |

### 5.7 Contradictions to resolve

1. **Who escalations go to.** The Head of Ops believes most go to compliance. Compliance says about
   1 in 7. *Check the ticket tags.*
2. **Handling time.** The 22-minute baseline (Head of Ops, from ticket timestamps) may be elapsed
   time, not effort; the ops lead estimates 12–15 hands-on. *Measure before setting the target.*
3. **Analyst cost.** The sponsor says ₹12 a minute; the deck example assumes ₹20. *Finance confirms.*
4. **"Full automation" vs four-eyes.** The sponsor's wish conflicts with compliance's hard rule. The
   sponsor already accepts human approval if outcomes improve, so we frame the pilot as
   draft-and-approve.
