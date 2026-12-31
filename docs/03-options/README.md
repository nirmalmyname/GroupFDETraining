# 03-options — Solution options (Sprint 1, increment 1.8)

> **SYNTHETIC DATA.** Northbridge and every number here are fictional. Evidence comes from
> [`../01-discovery/README.md`](../01-discovery/README.md),
> [`../02-value/README.md`](../02-value/README.md) and the synthetic tickets in
> [`../../data/breaks.csv`](../../data/breaks.csv).

**Status:** Day 4 Try it 1 is done (below). The options trade-off matrix for A / B / C (1.8) is added
on Day 5, using this table as input.

**Contents**

1. [Try it 1: place the six break types on the spectrum](#1-try-it-1-place-the-six-break-types-on-the-spectrum)
2. [Placed lower than we first thought](#2-placed-lower-than-we-first-thought)
3. [The placement we are least sure of](#3-the-placement-we-are-least-sure-of)
4. [What this means for options A, B and C](#4-what-this-means-for-options-a-b-and-c-input-to-day-5)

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
