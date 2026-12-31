# 03-options — Solution options, cost model and trade-off matrix (Sprint 1, increments 1.7 and 1.8)

> **SYNTHETIC DATA.** Northbridge and every number here are fictional. Evidence comes from
> [`../01-discovery/README.md`](../01-discovery/README.md),
> [`../02-value/README.md`](../02-value/README.md) and the synthetic tickets in
> [`../../data/breaks.csv`](../../data/breaks.csv).

**Status:**
- Day 4 Try it 1 (spectrum placement) is done.
- Token cost model for options A (Bedrock Knowledge Bases), B (Bedrock Flows) and C (Bedrock Agents) is
  done (1.7, token costs only).
- Day 5 weights (four stakeholder sets plus the agreed set), scored matrix, sensitivity and recommendation
  (1.8) are done.
- Still to do: the evidence sprint on ten breaks (Day 5 Lab 2) and the Pricing Calculator estimates
  (Day 4 Try it 3).

**Contents**

1. [Try it 1: place the six break types on the spectrum](#1-try-it-1-place-the-six-break-types-on-the-spectrum)
2. [Placed lower than we first thought](#2-placed-lower-than-we-first-thought)
3. [The placement we are least sure of](#3-the-placement-we-are-least-sure-of)
4. [What this means for options A, B and C](#4-what-this-means-for-options-a-b-and-c-input-to-day-5)
5. [Token cost model on Bedrock: KB (A), Flows (B), Agents (C)](#5-token-cost-model-on-bedrock-knowledge-bases-a-flows-b-agents-c-increment-17)
6. [Weights from the stakeholders (Day 5 Lab 1)](#6-weights-from-the-stakeholders-day-5-lab-1)
7. [The scored matrix (Day 5 Lab 3)](#7-the-scored-matrix-day-5-lab-3)
8. [Does the ranking survive other weights? (Day 5 Lab 4)](#8-does-the-ranking-survive-other-weights-day-5-lab-4)
9. [Recommendation](#9-recommendation)

---

## 1. Try it 1: place the six break types on the spectrum

**The spectrum** (Day 4 deck): **1** SaaS copilot → **2** managed AWS (Knowledge Bases, Agents) →
**3** deterministic workflow (Step Functions, Flows) → **4** agent framework on AgentCore → **5**
custom build.

**Rule:** move right only when the rung on the left cannot meet the success criteria. Every
placement must still respect the three facts: about 1,200 breaks a day; read-only lookups plus a
batch-only core; unapproved writes = 0.

| Break type | Share · per day | Input | Path | **Lowest rung** | One-line reason |
|------------|-----------------|-------|------|-----------------|-----------------|
| SSI mismatch | 28% · ~336 | **Structured** (custodian, BIC, account); free text when it arrives by email (20%) | **Fixed:** look up, compare, draft, approve | **3 Workflow** | The steps are known in advance ("check the reference record, then email"). The model is needed only to draft the message, and approval needs an audited fixed path |
| Missing or wrong allocation | 20% · ~240 | **Structured** (block vs allocation quantities) | **Fixed:** sum check | **3 Workflow** (rule step) | Allocations must sum to the block. That is arithmetic, not language; a model is used at most to draft the request to the investment manager |
| Price or quantity mismatch | 17% · ~204 | **Structured** (booked vs confirmed values) | **Fixed:** tolerance check per SOP-003 | **3 Workflow** (rule + model explanation) | The comparison is a rule (0.01% tolerance). A model only writes the explanation for the analyst and the counterparty |
| Unmatched confirmation | 15% · ~180 | **Structured** (affirmation status, time) | **Fixed:** chase on a schedule, escalate at 14:00 IST | **1 SaaS** (configure the confirmation platform's chase), else **3** | A repetitive, timed chase is a product feature, not a build. Check whether the confirmation platform already does it ⬇ §2 |
| Insufficient securities | 11% · ~132 | **Structured** (positions vs delivery) | **Fixed detection**; the decision is **human** | **3 Workflow** (alert, no model step) | Spotting the shortfall is deterministic. Funding and borrow decisions stay with people (Head of Ops), so there is nothing for a model to decide |
| Corporate-action impact | 9% · ~108 | **Free text** (event notices, custodian messages) | **Search:** read the notice, find the SOP, recompute entitlement | **2 Managed AWS** (knowledge base with citations) | The hard part is reading and citing documents, which is what a managed knowledge base does. The entitlement maths is a rule, and the analyst decides ⬇ §2, §3 |

**Evidence from the synthetic tickets** (300 historical tickets; per-type rates, **A**):

| Break type | Escalated | Open after T+2 | Via email | Vague description | Hands-on min | Share of analyst hours\* |
|------------|-----------|----------------|-----------|-------------------|--------------|--------------------------|
| SSI mismatch | 45% | 6% | 20% | 7% | 14.6 | **30%** |
| Allocation | 25% | 0% | 30% | 3% | 9.6 | 14% |
| Price / quantity | 22% | 4% | 10% | 8% | 10.9 | 14% |
| Unmatched confirmation | 22% | 11% | 0% | 9% | 9.0 | 10% |
| Insufficient securities | 48% | **15%** | 33% | 6% | 19.8 | 16% |
| Corporate action | **56%** | 4% | 15% | **15%** | **23.5** | 16% |

\* Share of analyst hours = per-day volume × hands-on minutes. The total is about 270 h/day, the
figure that does not yet reconcile with headcount (value doc, D6).

**Reading:**
- SSI mismatch is where the hours are (30%). Corporate action is only 9% of volume but 16% of hours,
  and it is the most escalated.
- Insufficient securities drives the most fails (15% open after T+2). Its fix is an **earlier alert**,
  not GenAI.

## 2. Placed lower than we first thought

Our "first thought" is the Day 2 discovery table (discovery §5.3).

| Break type | First thought (Day 2) | Now (Day 4) | Why it moved down |
|------------|-----------------------|-------------|-------------------|
| **Corporate-action impact** | RAG-heavy **agent** (rung 4) | **Managed knowledge base** (rung 2), plus a rule for entitlement | The "search" is reading notices and SOPs with citations, not choosing between tools. Once the terms are read (ratio, record date), entitlement is arithmetic. The analyst already decides. An agent would add a tool loop, cost and testing burden without changing who decides |
| **Unmatched confirmation** | RPA or workflow chase (rung 3) | **SaaS feature** (rung 1), with rung 3 as fallback | Timed chasing and escalation at 14:00 is a standard confirmation-platform capability. Configuring it beats building it. **Assumption:** the platform supports it (**UNKNOWN → confirmation platform owner**) |

Unchanged: SSI mismatch, allocation, price / quantity and insufficient securities stay on rung 3.
For three of them we now say explicitly that the model has **no decision step at all**; at most it
drafts the message.

## 3. The placement we are least sure of

**Corporate-action impact on rung 2.**

- **For rung 2:** notices are documents, a knowledge base answers with citations, and the analyst
  computes and approves the entitlement.
- **Against:** it is the messiest type in the data: 56% escalated, 23.5 hands-on minutes, and 15% vague
  descriptions. If resolving it means checking several sources in a varying order (custodian
  message, exchange notice, issuer terms, our position) and choosing what to do next, that is a
  *search* path, which argues for rung 4.
- **How we decide:**
  - In Sprint 2, run 10 synthetic corporate-action breaks through a knowledge-base-only flow.
  - If the analyst still has to do multi-step research on more than half of them, move the type to
    rung 4 and record the decision.
  - The cost of being wrong is low: at about 108 breaks a day, the type is small enough to keep
    manual while we learn.

Runner-up: **unmatched confirmation on rung 1**. It depends entirely on a platform feature we have
not confirmed.

## 4. What this means for options A, B and C (input to Day 5)

| Option | Rung | Break types it could handle on its own |
|--------|------|----------------------------------------|
| **A. Knowledge-base copilot** | 2 | Corporate action (answers with citations); SOP questions for every type. **Takes no actions or drafts** |
| **B. Deterministic workflow** | 3 | SSI, allocation, price / quantity, insufficient securities: **76% of volume** (28 + 20 + 17 + 11). With unmatched confirmation as the fallback, **91%** |
| **C. Agent with approval gate** | 4 | Everything, but **no break type needs it** at the lowest-rung test |

**Implications for Day 5:**
1. **No break type needs an agent.** Option C must justify itself on what does not fit a type:
   - vague or unclassifiable breaks (25 of 325 in the data, about 8%);
   - breaks with more than one cause;
   - corporate actions, if §3 tips to rung 4.

   For these, the cheaper alternative is **escalating to a person**, which the to-be map already
   does.
2. **The likely shape is B + A:** a workflow backbone for the pilot slice (SSI and allocation,
   consistent with the problem statement), using a knowledge base as a component for SOP citations
   and corporate-action notices.
3. **A note on our own code:** the skeleton's LangGraph graph has **fixed edges**. It behaves as a
   rung-3 workflow even though it is built with rung-4 tooling. Day 5 should decide whether that is
   acceptable (one codebase, easy to grow into C later) or whether to use Step Functions or Flows.
   The brief's Sprint 2 increments ask for a LangGraph agent, so record the trade-off either way.
4. **Hard limits for every option:** read-only lookups; approval before any outbound message; the
   Settlement Core only by batch file; unapproved writes = 0.

---

## 5. Token cost model on Bedrock: Knowledge Bases (A), Flows (B), Agents (C) (increment 1.7)

| Option | Service | How it spends tokens |
|--------|---------|----------------------|
| **A** Knowledge-base copilot | **Bedrock Knowledge Bases** (`RetrieveAndGenerate`) | Per question: embed the query, then one generation call. That call wraps the retrieved chunks and session history in the KB's prompt template |
| **B** Deterministic workflow | **Bedrock Flows** | Tokens are spent **only in prompt nodes**. Trade and SSI lookups run in **Lambda nodes**: no tokens. The **knowledge-base node** retrieves only, costing just the query embedding |
| **C** Agent with approval gate | **Bedrock Agents** | Every orchestration step re-sends the agent's prompt template, action-group schemas and a growing **scratchpad**. Querying the associated KB adds a response-generation call. **User confirmation** before `submit_for_approval` returns control to the analyst, and resuming costs one more step |

**Scope: model tokens only, as agreed.** Not counted yet: vector store, Flows node transitions,
Lambda, logging and people. The Pricing Calculator estimates (Day 4 Try it 3) add these.

**Rerun it:** `python3 docs/03-options/cost_model.py`. All inputs sit in one block at the top of the
script, each with a marker and source.

### 5.1 Inputs

Markers: **M** measured on the synthetic data pack or our code · **S** said by the client · **A**
assumption · **D** Day 4 deck teaching number (a placeholder).

| Input | Value | Marker | Source / reasoning |
|-------|-------|--------|--------------------|
| Breaks per day · working days per month | 1,200 · 22 | **S** · **D** | Ops dashboard · deck |
| Small model per 1M tokens (in / out) | $0.50 / $2.00 | **D** | Teaching numbers, **not real prices**. Replace from the calculator for the chosen models and region |
| Large model per 1M tokens (in / out) | $3.00 / $15.00 | **D** | As above |
| Embedding model per 1M tokens | $0.02 | **A** | For KB queries and ingestion |
| KB chunk size × results returned | 300 × 5 = **1,500 tokens** retrieved | **A** | KB default fixed-size chunking and default result count |
| Prompt caching | **Off in the base case**; one "where supported" row | **A** | These managed services build the prompts. Check current Bedrock docs for whether caching applies to KB generation, Flows prompt nodes and Agents orchestration for your model |
| Cache read · write · minimum prefix | 10% · 125% of input price · 1,024 tokens | **A** | Used only in the caching row |
| Batch inference discount | 50% | **A** | Nightly judge only; nobody waits for it |
| Break text · `get_trade` · `get_ssi` result | 60 · 114 · 94 tokens | **M** | Means over the 325 synthetic breaks |
| Breaks via email · vague | 18% · 8% | **M** | `source_channel`; reason-code-only descriptions |
| Types that get a proposal (SSI, allocation, price) | 65% | **M** | Try it 1 |
| Proposals that need a message | 90% | **A** | Others close with a note |
| Counterparty email body | 900 tokens | **A** | Emails are not generated yet |
| **A**: questions per break · KB template + our instructions · session history | 3 for 80% of breaks · 800 · 300 | **D** · **A** · **A** | Deck assumption; KB generation template ~500 + 300 of ours |
| **C**: orchestration prompt (fixed part) | 3,000 tokens | **A** | Agents orchestration template ~1,900 + instructions 400 + 4 action-group schemas × 150 (`get_trade`, `get_ssi`, `get_allocations`, `submit_for_approval`) + KB description 100 |
| **C**: rationale per step | 150 tokens | **A** | Written as output and **kept in the scratchpad**, so it is re-read as input on every later step |
| **C**: KB response-generation call | 600 template + 50 query + 1,500 chunks → 300 out | **A** | Runs when the agent queries its associated KB |

### 5.2 Calls per break, by option

**A. Bedrock Knowledge Bases.** Analysts ask; answers cite SOPs. No actions, no drafts.

| Call | Model | Per break | In | Out | Cost / month |
|------|-------|-----------|----|-----|--------------|
| Embed the question | Embedding | 2.4 (3 × 80%) | 50 | — | $0.06 |
| `RetrieveAndGenerate` answer with citations | Large | 2.4 | **2,710** (template 800 + query 50 + break 60 + chunks 1,500 + history 300) | 300 | **$800** |

**B. Bedrock Flows.** Input → classify → condition (route by type) → Lambda lookups → KB node →
propose → draft → output.

| Node / call | Model | Share | In (fixed + varying) | Out | Cost / month |
|-------------|-------|-------|----------------------|-----|--------------|
| Prompt node: classify into 6 types (JSON) | **Small** | 103% (3% retries) | 1,200 + 100 | 60 | $21 |
| Prompt node: extract fields from email | Small | 18% | 400 + 900 | 150 | $5 |
| Lambda nodes: `get_trade`, `get_ssi` | — | 60% | **no tokens** | — | $0 |
| KB node: retrieve SOP chunks | Embedding | 60% | 50 | — | $0.02 |
| Prompt node: propose resolution | **Large** | 60% (65% × not vague) | 1,100 + 1,768 (facts 268 + chunks 1,500) | 400 | **$231** |
| Prompt node: draft counterparty message | Large | 54% | 1,100 + 668 | 350 | $150 |
| Batch inference: nightly quality judge | Large, **batch** | 54% | 1,000 + 800 | 150 | $54 |

**C. Bedrock Agents.** The agent chooses the next action in a loop. Every step re-sends the whole
orchestration prompt.

| Path | Share | Orchestration steps | In per break | Out per break | Cost / month |
|------|-------|---------------------|--------------|---------------|--------------|
| Full: `get_trade` → `get_ssi` → query KB → propose → draft → `submit_for_approval` (confirmation) → resume | 60% | 7 + 1 KB call | **32,264** | 2,440 | **$2,106** |
| Short: `get_trade` → escalate | 40% | 2 | 6,524 | 480 | $284 |
| Batch inference: nightly quality judge | 54% | — | 1,800 | 150 | $54 |

How the full path grows:
- The prompt is 3,100 tokens at step 1, then 3,424, 3,728, 4,238, 4,788, 5,288 and finally 5,548.
- Each step adds the last step's rationale and action (210–550 tokens) plus the new observation
  (trade 114, SSI 94, KB answer 300).
- The KB call adds 2,150 tokens in and 300 out.

### 5.3 Results

| Option | Tokens in / month | Tokens out / month | **Per month** | Per year | **Per break** | Per year (₹) |
|--------|-------------------|--------------------|---------------|----------|---------------|--------------|
| **A** Knowledge Bases | 174.9M | 19.0M | **$800** | $9,604 | $0.030 · ₹2.58 | ₹8.2 lakh |
| **B** Flows | 138.3M | 15.8M | **$460** | $5,524 | **$0.017 · ₹1.48** | ₹4.7 lakh |
| **C** Agents | 604.2M | 45.7M | **$2,444** | $29,333 | $0.093 · ₹7.87 | ₹24.9 lakh |
| B, with caching where supported | | | $378 | $4,541 | $0.014 · ₹1.22 | ₹3.9 lakh |
| C, with caching where supported | | | $1,128 | $13,537 | $0.043 · ₹3.63 | ₹11.5 lakh |

₹ at ₹85 per $ (**A**). Per year = 12 × monthly (264 working days). One-off: KB ingestion embeds about
180,000 tokens (150k corpus + 20% overlap) for **$0.004 per full sync**, which is negligible.

### 5.4 What the input, output, reasoning, cache and batch lines tell us

- **C pays for its own prompt again and again.**
  - The fixed orchestration prompt, re-sent at every step, is **49% of C's cost**.
  - The rationale, written once and then re-read at every later step, is **18%**.
  - That is why C costs **5.3× B** without caching and about **3× B** with it.
- **Input vs output.** Output is **36% of A's** cost, **41% of B's** and **27% of C's**. C is
  input-heavy because of the loop.
- **Reasoning.** Bedrock Agents' rationale is the agent's visible reasoning and is billed twice in
  effect (as output, then as input). Adding **native thinking** of 500 tokens per step pushes C to
  **$3,432** (+40%). B and A have no reasoning step; each call does one bounded job.
- **Caching:**
  - **C** gains most ($2,444 → $1,128), because each step re-reads the last.
  - **B** gains 18% ($460 → $378), because only the fixed prefixes of its prompt nodes repeat.
  - **A** gains nothing: its 800-token template is below the cache minimum, and retrieved chunks
    change per question.
  - Confirm support per service before counting on any of it.
- **Retrieval size.** Retrieved chunks are **55% of A's input**. Returning 10 results (or using
  600-token chunks) costs A +36%, B +15% and C +3%. C is barely affected because the KB answer, not
  the raw chunks, goes back into orchestration.
- **Batch.** Only the nightly judge qualifies; it halves that line ($109 → $54).
- **Model choice.** B's large-model nodes are 94% of its cost. Classifying on the large model adds
  $110 a month: affordable, but let the golden set decide (Q1 floor 85%).

### 5.5 Sensitivity line (token cost per month; one change at a time)

| Change | A (KB) | B (Flows) | C (Agents) |
|--------|--------|-----------|------------|
| **Base case (no prompt caching)** | **$800** | **$460** | **$2,444** |
| Prompt caching where supported | $800 | $378 | $1,128 |
| KB returns 10 results, not 5 | $1,085 | $531 | $2,515 |
| KB chunks 600 tokens, not 300 (same effect as above) | $1,085 | $531 | $2,515 |
| Volume +35% sustained (rebalance days run 30–40% higher, **S**) | $1,080 | $621 | $3,300 |
| A: KB query reformulation on | $1,057 | $460 | $2,444 |
| A: 5 questions per break, not 3 | $1,334 | $460 | $2,444 |
| B: classify on the large model | $800 | $570 | $2,444 |
| C: rationale 300 tokens per step, not 150 | $800 | $460 | $2,895 |
| C: native thinking +500 tokens per step | $800 | $460 | $3,432 |
| C: session memory summary on (needed for email threads, Sprint 3) | $800 | $460 | $2,880 |

**Reading:**
- **B (Flows) is cheapest under every single change**, and it is the only option besides C that
  drafts.
- C's token bill is driven by its **loop design** (steps × prompt size), not by volume alone.
  Capping steps and keeping rationale short matter as much as the model price.
- **Tokens stay small next to analyst time:** $0.017–0.093 a break against about ₹162 of analyst
  time a break (ROI model). Control, quality and build effort will decide the option, not token
  price.

### 5.6 Pilot scope and the link to the ROI model

**Pilot** (problem statement: SSI and allocation, one day-shift team of ~600 breaks a day, 48% in the
slice, 40 working days):

| Option | Per month | 40-day pilot |
|--------|-----------|--------------|
| A Knowledge Bases | $400 | $728 ≈ ₹0.62 lakh |
| **B Flows** | $173 | **$315 ≈ ₹0.27 lakh** |
| C Agents | $995 | $1,809 ≈ ₹1.54 lakh |

**Feeding ROI v1** (value doc, Part D):
- The ROI used a **₹5 per break run-cost placeholder** (I9). Tokens alone are ₹1.48 for B (Flows)
  and ₹7.87 for C (Agents), so **the placeholder is too low for Option C**.
- If C is chosen, rerun payback with at least ₹8 per break **before** adding the non-token lines.
- For B, the remaining ₹3.52 has to cover the vector store, Flows and Lambda.
- Proposed follow-up for the Client Lead (Day 4 daily assignment): rerun payback once Try it 3 gives
  the non-token lines.

### 5.7 Least certain inputs (Try it 3 asks for three)

| # | Input | Why uncertain | How to firm it up |
|---|-------|---------------|-------------------|
| 1 | **Prices** (model, embedding, cache, batch) | Deck teaching numbers, not current Bedrock prices for our models and region | Pricing Calculator, Try it 3 |
| 2 | **C's orchestration prompt size and step count** | The Agents template, action-group schemas and rationale length vary by model and configuration; loops add steps | Read the real token counts from the agent **trace** on the 10-break Sprint 2 run; cap steps |
| 3 | **Retrieved tokens per call** (5 × 300) | Default chunking may not suit 40+ SOPs, some contradictory. Larger chunks or more results raise A most | Tune and measure on the KB in Sprint 2 (increments 2.3–2.5) |

Also open:
- whether prompt caching is supported for each service and model;
- email size (emails are not generated yet);
- whether we enable Agents session memory.

---

## 6. Weights from the stakeholders (Day 5 Lab 1)

**Method (Day 5 deck):** weights come from the client's priorities, not ours. Each set sums to 100
and is **locked before scoring**. Other sets are tested openly afterwards, never tuned to the totals.

**Gates come before weights.** The hard gates in the criteria sheet are pass / fail, not weighted:
- H1: no message or write without a named approver;
- H2: no full account numbers in logs;
- H3: data stays in the approved region.

| Gate | A · Knowledge Bases | B · Flows | C · Agents |
|------|---------------------|-----------|------------|
| H1 named approver before any send or write | ✅ Sends and writes nothing | ✅ The flow ends at a draft; the analyst approves in the ops console | ✅ Possible: `submit_for_approval` with user confirmation (return of control) |
| H2 no full account numbers | ✅ Reads SOPs only | ✅ Masked in the Lambda lookup before any prompt node | ✅ Possible: masked in the action-group Lambda; traces need checking too |
| H3 approved region only | ✅ Configurable | ✅ Configurable | ✅ Configurable (check that the agent's model is available in-region) |

All three can pass, so all three are scored. How *hard* each gate is to hold shows up under
Security.

### 6.1 Four stakeholder weight sets

**Synthetic role-play elicitation.** W1–W3 come from the Day 2 interviews. W4 is a **proxy**: the
enterprise architect and information security have not been interviewed yet, so their weights are
inferred from the stakeholder map and the brief (marked **A**).

| Set | Fit | Cost | Feasibility | Adoption | Security | Why, in their words |
|-----|-----|------|-------------|----------|----------|---------------------|
| **W1 Head of Settlement Ops** (sponsor) | **40** | 20 | 15 | 10 | 15 | "Halve the time per break", "fewer fails". He pays and judges the pilot on outcomes. Cost per break matters to him; risk only as "no new risk" |
| **W2 Ops team lead** | 25 | 10 | 15 | **35** | 15 | "A draft I'd be happy to sign", "my analysts decide". Her worry is a "headcount play". She cares whether her team will use it, not about price |
| **W3 Compliance officer** | 20 | 10 | 15 | 15 | **40** | "Nothing goes to a counterparty without four eyes"; a full account number in a log is a hard no. Security dominates |
| **W4 Enterprise architect + InfoSec** (proxy, **A**) | 20 | 15 | **30** | 10 | 25 | "Which approved platform is this on?", "where does the data go?". Standard integration patterns and data exposure first |

### 6.2 The agreed set (locked before scoring)

| Fit | Cost | Feasibility | Adoption | Security |
|-----|------|-------------|----------|----------|
| **30** | **15** | **20** | **15** | **20** |

Reasons:
- **Fit 30:** the sponsor funds outcomes, and Fit is the only criterion tied directly to the success
  criteria (P1, O1, Q1). It is the deck's usual starting point and lies between the sponsor (40) and
  the others (20–25).
- **Security 20:** compliance is the gatekeeper, but the non-negotiables are already **gates**
  (above). Weighting security at W3's 40 would count the same risk twice.
- **Feasibility 20:** 22 program days, one team, and a batch-only core. An option we cannot finish is
  worth nothing at the Sprint 2 gate.
- **Adoption 15:** the ops lead's concern is real and is scored with interview evidence. The
  draft-and-approve design already answers much of it.
- **Cost 15:** the token cost model shows $0.017–0.093 a break, against about ₹162 of analyst time.
  Run cost is unlikely to decide this; build cost is still unknown.

## 7. The scored matrix (Day 5 Lab 3)

**Scale (deck anchors):**
- **Fit:** 1 barely moves the metrics · 5 meets or beats every target.
- **Cost:** 1 highest of the three · 5 lowest.
- **Feasibility:** 1 needs skills or tools we lack · 5 we can build it comfortably.
- **Adoption:** 1 users would resist · 5 users would pull it in.
- **Security:** 1 large open risks · 5 risks small and controlled.

Each option is scored **as we would build it** (sections 4–5), not as its label. **G** marks a
guess, with how to check it.

| Criterion | A · Knowledge Bases | B · Flows | C · Agents |
|-----------|---------------------|-----------|------------|
| **Fit** | **2.** It only shortens "read the SOP" (3 of 13.5 hands-on min, process map C2). Even removing that step entirely saves 22%; realistically about 11%, because the analyst still reads the answer. That is **below the P1 floor (−20%)**. It does not touch the four screens or the blank email. It helps P2 (precautionary escalations) and Q2 (citations) | **4.** Gathers facts, cites SOPs and drafts for the types it covers: 13.5 → 6 min per assisted break (C4). 76% of volume is on rung 3 (Try it 1). At 60% coverage the net saving is about 33%, above the floor but below the −40% target (value doc, Part B §6). The 8% vague breaks escalate | **4 (G).** Same human touchpoints as B (C3). It may also work some vague or multi-cause breaks (8%), but Try it 1 found no break type that needs it. Its accuracy varies more run to run. *Check:* run the Sprint 2 ten-break comparison |
| **Cost** | **5 (G on build).** Lowest build: managed KB plus a chat UI. Run $800 a month (§5) | **4.** **Lowest run** cost: $460 a month, ₹1.48 a break (§5). Build is moderate: a flow, 3–4 prompt nodes and two Lambdas | **1.** Highest run cost: $2,444 a month, **5.3× B**, and ₹7.87 a break, above the ROI's ₹5 placeholder. Highest build and test cost (trajectory evals, prompt tuning) |
| **Feasibility** | **5.** A managed service the brief builds anyway (increment 2.3); few moving parts | **4.** Flows, Lambda nodes and a KB node are standard. Approval sits outside the flow in the ops console. Our skeleton's fixed-edge graph maps onto it step for step (§4) | **3 (G).** Action groups, user confirmation, KB association and the rationale behaviour all need tuning. It is non-deterministic, so it needs trajectory evals (4.2). *Check:* how quickly a seat holder gets one break through end to end |
| **Adoption** | **3.** Useful for new joiners (3-month ramp; a third of escalations are precautionary). But the ops lead asked for "the four-screen part and a draft", and A gives neither. The sponsor will not see the time halved | **4.** Matches what each stakeholder said they would accept: a draft the analyst signs, with analysts deciding (ops lead); draft-and-approve with an audit trail (compliance); human approval if time drops (sponsor). Not 5 until analysts try it (assumption A3) | **3 (G).** The same draft experience as B, but less predictable ("why did it look there?"). It fuels the "headcount play" fear, and the gatekeeper has to accept an autonomous loop. *Check:* ops lead reaction in the Sprint 2 demo |
| **Security** | **5.** Read-only SOP Q&A, with no SSI access and nothing outbound. The remaining risk is a poisoned or outdated SOP (threat seed), mitigated by citations | **4.** Reads confidential SSI (masked in the Lambda), and drafts go out only after approval. A **fixed path** means injected email text can only affect the extract and draft nodes; it cannot choose tools | **2.** The agent chooses its tools, so **prompt injection through counterparty email can steer tool use** (excessive agency, OWASP LLM). The trace and scratchpad must also be kept free of account numbers. Manageable with narrow read-only action groups and user confirmation, but the open risks are larger than A or B (the deck's own example cell) |

### 7.1 Weighted totals (agreed weights 30 / 15 / 20 / 15 / 20)

| Option | Fit ×30 | Cost ×15 | Feas ×20 | Adopt ×15 | Sec ×20 | **Total** |
|--------|---------|----------|----------|-----------|---------|-----------|
| A · Knowledge Bases | 2 | 5 | 5 | 3 | 5 | **3.80** |
| **B · Flows** | 4 | 4 | 4 | 4 | 4 | **4.00** |
| C · Agents | 4 | 1 | 3 | 3 | 2 | **2.80** |

Total = Σ (score × weight) ÷ 100.

**A challenge we put to ourselves** (Day 5 Lab 5, "all threes"): B's row is flat 4s. Each 4 has its
own evidence above, and no B cell is a guess. B is the only option with **no criterion below 4**,
while A and C each have a weak point (Fit 2; Cost 1 and Security 2). The flat row is a finding, not
a lazy score.

## 8. Does the ranking survive other weights? (Day 5 Lab 4)

| Weight set (Fit, Cost, Feas, Adopt, Sec) | A | B | C | Leader |
|------------------------------------------|---|---|---|--------|
| **Agreed: 30, 15, 20, 15, 20** | 3.80 | **4.00** | 2.80 | **B** by 0.20 |
| W1 Head of Settlement Ops: 40, 20, 15, 10, 15 | 3.60 | **4.00** | 2.85 | **B** by 0.40 |
| W2 Ops team lead: 25, 10, 15, 35, 15 | 3.55 | **4.00** | 2.90 | **B** by 0.45 |
| W3 Compliance officer: 20, 10, 15, 15, 40 | **4.10** | 4.00 | 2.60 | **A vs B: tie** (0.10) |
| W4 Enterprise architect + InfoSec (proxy): 20, 15, 30, 10, 25 | **4.20** | 4.00 | 2.65 | **A** by 0.20 |
| Deck stress test, cost-heavy: 10, 40, 20, 15, 15 | **4.40** | 4.00 | 2.15 | **A** by 0.40 |

**Reading:**
1. **The leader changes with reasonable weights**, and the deck says we must say so. B leads for the
   sponsor, the ops lead and the agreed set. A ties for compliance and leads for the
   architect/InfoSec proxy and the cost-heavy test.
2. **The B-vs-A decision reduces to one rule.** With these scores, **B beats A whenever
   3 × Fit weight + 2 × Adoption weight > 100.**

   | Set | 3 × Fit + 2 × Adoption | Leader |
   |-----|------------------------|--------|
   | Agreed | 120 | B |
   | W1 | 140 | B |
   | W2 | 145 | B |
   | W3 | 90 | A |
   | W4 | 80 | A |

   The debate is really about **how much the client cares about moving the success criteria**.
3. **C never leads.** It comes **last under every weight set above**. Its Fit 4 is outweighed by
   Cost 1 and Security 2 everywhere. Even a fit-only extreme (60, 10, 10, 10, 10) only lifts it
   above A (3.30 vs 3.00), never above B (4.00).
4. **The sensitive cell is A's Fit (2).** Raising it to 3 makes A tie or beat B under the agreed
   weights (4.10). So **this one cell needs the strongest evidence**. It rests on the process map: A
   cannot shorten the four screens or the blank email, and even removing all SOP reading saves at
   most 22%, about 11% realistically, below the P1 floor. The Lab 2 evidence sprint should test it
   directly.

## 9. Recommendation

*(The deck suggests a separate `recommendation.md`. It is kept here at the user's request, in the
deck's format.)*

**PREFERRED: Option B — deterministic workflow on Bedrock Flows, with a Bedrock Knowledge Base as a
component for SOP citations. Weighted total 4.00 against 3.80 (A) and 2.80 (C), on the agreed
weights.**

**BECAUSE:**
1. **It is the only option that clears the P1 floor at a manageable risk.**
   - Analyst time on an assisted break falls from 13.5 to about 6 minutes (process map C4), a net
     ~33% at 60% coverage.
   - A tops out around 11–22%, below the −20% floor.
   - C reaches B's fit only at far higher cost and risk.
2. **It matches what every interviewed stakeholder said they would accept.** The ops lead wants "the
   four-screen part and a draft I'd be happy to sign". Compliance wants draft-and-approve with a
   named approver and an audit trail. The sponsor will accept human approval "if it halves the time".
   The fixed path makes the four-eyes and masking gates (H1, H2) easy to **show**, not just claim.
3. **It is the cheapest option to run and fits the work.**
   - $460 a month in tokens (₹1.48 a break), against $800 for A and $2,444 for C (§5).
   - Try it 1 found that 76% of volume follows a fixed path and that **no break type needs an
     agent**.
   - Using A's knowledge base inside B keeps A's best feature (cited SOP answers) at almost no extra
     cost.

**RISKS still open, and how we check them:**

| Risk | Check |
|------|-------|
| B may not reach the −40% P1 target at 60% coverage (it reaches ~33%) | The lever is coverage (P3, re-scoped to the slice; value doc D7). Measure it in the Sprint 2 ten-break run |
| Messy breaks (8% vague, multi-cause) fall outside the fixed path | They escalate to a person by design. Track the escalation rate (P2) and required-escalation recall (G2) |
| Scores rest on said (S) and assumed (A) inputs; no spike run yet | Day 5 Lab 2: hand-label ten breaks across all six types and run B's classify prompt. Log prompt, result and tokens in a spike log. Treat ten as a signal, not a rate |
| The ranking flips under compliance and architect weights | Present the sensitivity table (§8) openly. Interview the architect and InfoSec to replace the W4 proxy |
| The brief's Sprint 2 increments ask for a LangGraph agent | Record the decision: B's workflow can be built as a fixed-edge graph (our skeleton) or as a Flow. Decide with the Solution Architect before Sprint 2 |

**WE WOULD CHOOSE DIFFERENTLY** (one condition of each kind, as the deck asks):
- **Choose A** if a **priority** changes: the sponsor adopts compliance- or architect-style weights
  (security ≥ 35, or feasibility ≥ 30) so that **3 × Fit + 2 × Adoption ≤ 100**, and accepts a
  pilot that informs analysts rather than one that halves handling time.
- **Choose C** if a **fact** changes: the evidence sprint or the Sprint 2 run shows that **more than
  about 20% of in-slice breaks** do not fit a fixed path (multi-cause, vague, cross-system). Then B's
  coverage stalls below the P1 floor and an agent's flexibility becomes worth its 3–5× token cost.
- **Choose C, or widen B,** if a **constraint** changes: Settlement Core opens an API, or compliance
  accepts analyst approval of a copilot draft as four-eyes (process map C5, Q1). Either makes richer
  actions worth automating behind an approval gate.
- **Choose A first as a stepping stone** if a **constraint** tightens: InfoSec does not clear SSI data
  for model prompts in time. A needs no SSI access and can go live while B's data path is approved.

**Three-minute pitch** (Day 5 Lab 6, five beats):
1. **Answer:** a fixed-step workflow on Bedrock Flows that gathers the facts, cites the SOP and
   drafts the message, with the analyst approving every send.
2. **Why:** it is the only option that clears the time-saving floor without new risk, it is what
   your ops lead and compliance officer said they would accept, and it is the cheapest to run.
3. **Evidence:**
   - 13.5 → 6 analyst minutes per assisted break;
   - ₹1.48 a break in tokens, against about ₹162 of analyst time;
   - 76% of breaks follow a fixed path.
4. **Risks:** it may land at about a third faster rather than half; messy breaks still go to people;
   our numbers are mostly said, not yet measured.
5. **What changes it:** if security or feasibility outweigh time saved, start with the knowledge-base
   copilot. If more than a fifth of breaks don't fit fixed steps, move to an agent.
