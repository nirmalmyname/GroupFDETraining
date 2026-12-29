# GroupFDETraining — Settlement Desk Copilot (SDC)

A multi-step AI copilot that helps Northbridge Securities' settlement desk clear trade breaks faster,
**without adding risk**: it triages a break, grounds its answer in the SOPs, looks up trade and SSI
data through read-only tools, drafts a counterparty message, and **waits for a human to approve**
before anything is sent or written.

Project brief: [`Documents/Evolving_Project_Settlement_Desk_Copilot.pdf`](Documents/) (program PDFs live in `Documents/`)

## Team and roles

Roles rotate every sprint; nobody holds the same role twice. Every merge is reviewed by someone in a
**different** role.

| Member | Sprint 1 | Sprint 2 | Sprint 3 | Sprint 4 |
|--------|----------|----------|----------|----------|
| M1 — _name_ | Client Lead | Trust & Eval | Platform | Builder |
| M2 — _name_ | Architect | Client Lead | Trust & Eval | Platform |
| M3 — _name_ | Builder | Architect | Client Lead | Trust & Eval |
| M4 — _name_ | Platform | Builder | Architect | Client Lead |
| M5 — _name_ | Trust & Eval | Platform | Builder | Architect |

## Repository layout

```
backend/                 Python (uv, ruff, pytest)
  src/sdc/
    api/                 FastAPI front door for the ops console
    agent/               LangGraph agent: graph.py, state.py, prompts.py, nodes/
    llm/                 Bedrock Converse client, FakeLLM, structured-output + retry
    rag/                 SOP chunking (ingest.py) and cited retrieval (retriever.py)
    mcp_servers/         trade_lookup/ and ssi_lookup/ read-only MCP servers
    integrations/        settlement_batch.py — batch-file bridge to legacy Settlement Core
    guardrails/          account-number redaction (Bedrock Guardrails added in Sprint 3)
    observability/       redacting structured logs; Langfuse hook (Sprint 4)
    domain/              Pydantic models + read-only data access
  tests/                 pytest
  evals/                 golden_set.jsonl, run_evals.py (CI eval gate)
frontend/                React + TypeScript (Vite, Vitest, Testing Library) — analyst ops console
data/                    synthetic sample data only (breaks, trades, SSI, SOPs)
Documents/               program brief and day-by-day PDFs
docs/                    01-discovery … 07-runbook — one folder per artefact area
infra/                   CDK or Terraform (Sprint 4)
.github/workflows/       CI: ruff, pytest, eval gate, typecheck, vitest, build
```

## How the agent works

```
intake → classify → extract → retrieve_sop → lookup ─┬→ propose → approve ⏸ ─┬→ act → log
                                                     │                       └→ log   (reject)
                                                     └→ escalate → log        (unknown / low confidence / no SOP)
```

- **classify** — structured triage call; output validated against `TriageResult`, retried if invalid.
- **retrieve_sop** — every proposal cites `doc_id § section`.
- **lookup** — `get_trade` / `get_ssi`; SSI account numbers are masked at the tool boundary.
- **approve** — a LangGraph `interrupt()`: the graph pauses until an analyst approves, edits or rejects.
- **act** — only reachable through approval; currently a simulated outbox.

Runs fully **offline by default** (`SDC_LLM_PROVIDER=fake`, local keyword retriever), so tests and demos
need no AWS. Switch to Bedrock with `SDC_LLM_PROVIDER=bedrock SDC_BEDROCK_MODEL_ID=…` — see
[`backend/.env.example`](backend/.env.example).

## Quick start

Prerequisites: [uv](https://docs.astral.sh/uv/), Node 22+.

```bash
make install        # uv sync + npm ci

make dev-api        # terminal 1 → http://127.0.0.1:8000/docs
make dev-web        # terminal 2 → http://127.0.0.1:5173
```

**In SageMaker Studio** use `make dev-web-studio` instead and open
`https://<your-studio-domain>/jupyterlab/default/proxy/absolute/5173/` in the browser.

Useful commands:

```bash
make test           # pytest + vitest
make lint           # ruff check/format + tsc
make format         # auto-fix with ruff
make eval           # offline eval over evals/golden_set.jsonl
make check          # everything CI runs

cd backend && uv add <pkg>            # runtime dependency
cd backend && uv add --dev <pkg>      # dev dependency
cd backend && uv run sdc-mcp-trade    # run an MCP server over stdio
```

## Rules of the road

- Small PRs, one per increment; use the PR template.
- No real client data, no secrets, no model keys in the repo, notebooks or logs.
- Disclose AI-assisted commits; the author must be able to explain every line.
- PRs that change prompts or retrieval run the offline eval (`make eval`) and report before/after.

## Where the skeleton stops (`TODO(sprint-N)` markers in the code)

| Increment | What's left |
|-----------|-------------|
| 1.0 | First real Bedrock Converse call (`SDC_LLM_PROVIDER=bedrock`) |
| 2.1 | Token → cost per call |
| 2.2 | Let the model choose tools instead of the rule in `nodes/lookup.py` |
| 2.3 / 2.4 | Bedrock Knowledge Base over SOPs in S3; KB vs LangChain comparison |
| 2.6 | Textract / Bedrock field extraction in `nodes/extract.py` |
| 2.7 | `MCPToolClient` so the agent reaches tools only through MCP |
| 3.x | AgentCore deploy, durable checkpointer/memory, Bedrock Guardrails, S3 batch drop |
| 4.x | Golden set → 40 cases, RAG/trajectory/judge evals, Langfuse, IaC |
