# 03-options — Solution options and cost model (Sprint 1, increments 1.7 and 1.8)

> **SYNTHETIC DATA.** Northbridge and every number here are fictional. Evidence comes from
> [`../01-discovery/README.md`](../01-discovery/README.md),
> [`../02-value/README.md`](../02-value/README.md) and the synthetic tickets in
> [`../../data/breaks.csv`](../../data/breaks.csv).

**Status:**
- Day 4 Try it 1 (spectrum placement) is done.
- Token cost model for options A (Bedrock Knowledge Bases), B (Bedrock Flows) and C (Bedrock Agents) is
  done (1.7, token costs only).
- Next: the Pricing Calculator estimates (Try it 3) and the Day 5 trade-off matrix (1.8).

**Contents**

1. [Try it 1: place the six break types on the spectrum](#1-try-it-1-place-the-six-break-types-on-the-spectrum)
2. [Placed lower than we first thought](#2-placed-lower-than-we-first-thought)
3. [The placement we are least sure of](#3-the-placement-we-are-least-sure-of)
4. [What this means for options A, B and C](#4-what-this-means-for-options-a-b-and-c-input-to-day-5)
5. [Token cost model on Bedrock: KB (A), Flows (B), Agents (C)](#5-token-cost-model-on-bedrock-knowledge-bases-a-flows-b-agents-c-increment-17)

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
