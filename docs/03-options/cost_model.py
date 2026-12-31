"""Token cost model for options A, B and C on Amazon Bedrock (Day 4, increment 1.7). Tokens only.

  Option A  Bedrock Knowledge Bases  (RetrieveAndGenerate: analysts ask, answers cite SOPs)
  Option B  Bedrock Flows            (prompt nodes + knowledge-base node + Lambda nodes)
  Option C  Bedrock Agents           (orchestration loop + action groups + associated KB)

Rerun:  python3 docs/03-options/cost_model.py        (stdlib only; prints the tables in README §5)

Every input is in INPUTS, each with a marker:
  M  measured on the synthetic data pack / our code   S  said by the client
  A  our assumption                                    D  Day 4 deck teaching number (placeholder)
Prices are the deck's TEACHING numbers, not real Bedrock prices: replace from the Pricing
Calculator. Non-token charges (vector store, Flows node transitions, Lambda, logging) are
deliberately excluded for now.
"""

from dataclasses import dataclass, field

INPUTS = {
    # ---- Volume ----
    "breaks_per_day": 1200,  # S  ops dashboard
    "days_per_month": 22,  # D  deck
    "usd_to_inr": 85.0,  # A  same rate as the ROI model
    # ---- Prices, USD per 1M tokens ----
    "small_in": 0.50, "small_out": 2.00,  # D  teaching numbers
    "large_in": 3.00, "large_out": 15.00,  # D  teaching numbers
    "embed_in": 0.02,  # A  embedding model for KB queries and ingestion; check calculator
    "cache_read_factor": 0.10,  # A  cached input at ~10% of input price (if supported)
    "cache_write_factor": 1.25,  # A  cache write at ~125% of input price
    "min_cacheable": 1024,  # A  shorter prefixes are not cached
    "cache_writes_per_day": 120,  # A  re-written ~every 5 min over a 10-hour day
    "batch_discount": 0.50,  # A  Bedrock batch inference vs on-demand
    # ---- Knowledge base (shared by A, B, C) ----
    "kb_chunk_tokens": 300,  # A  KB default fixed-size chunking (~300 tokens)
    "kb_results": 5,  # A  default number of retrieved results
    "kb_corpus_tokens": 150_000,  # A  ~40 SOPs + 10 policy extracts x ~3,000 tokens
    "kb_overlap": 0.20,  # A  default chunk overlap
    # ---- Shares of breaks (synthetic tickets unless marked) ----
    "share_email": 0.18,  # M  source_channel = counterparty_email
    "share_vague": 0.08,  # M  reason-code-only descriptions -> escalate
    "share_proposal_types": 0.65,  # M  SSI + allocation + price/qty (Try it 1)
    "share_needs_message": 0.90,  # A  of proposals; others close with a note
    "classify_retry_rate": 0.03,  # A  invalid JSON on first try
    # ---- Token sizes ----
    "tok_break": 60,  # M  description ~22 + ids and dates
    "tok_trade": 114,  # M  mean get_trade result
    "tok_ssi": 94,  # M  mean get_ssi result (account masked)
    "tok_query": 50,  # A  analyst question / retrieval query
    "tok_email": 900,  # A  free-form email with forwarded text (not generated yet)
    "tok_answer_out": 400,  # D  proposal with citations
    "tok_draft_out": 350,  # D  counterparty message
    # ---- Option A: KB RetrieveAndGenerate ----
    "a_questions": 3,  # D  questions per break, for 80% of breaks
    "a_share": 0.80,  # D
    "a_template": 800,  # A  KB generation prompt template ~500 + our instructions ~300
    "a_history": 300,  # A  session history carried into the next question (avg)
    "a_out": 300,  # D  answer with citation markers
    "a_query_reformulation": False,  # A  KB query decomposition off by default
    # ---- Option C: Bedrock Agents ----
    "c_static": 3000,  # A  orchestration template ~1,900 + instructions 400 + 4 action schemas x150 + KB desc 100
    "c_rationale": 150,  # A  rationale written per step; stays in the scratchpad (re-sent as input)
    "c_kb_template": 600,  # A  KB response-generation prompt used when the agent queries the KB
    "c_kb_out": 300,  # A  KB response passed back into orchestration
    "c_memory": False,  # A  session-summary memory (needed in Sprint 3 for email threads)
    "c_native_thinking": 0,  # A  extra native reasoning tokens per step (billed as output, not carried)
    # ---- Sensitivity knobs ----
    "classify_model": "small",  # D  start small
}  # fmt: skip
I = INPUTS


def price(model: str) -> tuple[float, float]:
    return {"small": (I["small_in"], I["small_out"]), "large": (I["large_in"], I["large_out"])}[model]


def retrieved() -> int:
    return I["kb_chunk_tokens"] * I["kb_results"]


@dataclass
class Call:
    """A model call made `share` times per break (share can exceed 1 for repeated calls)."""

    name: str
    model: str  # small | large | embed
    share: float
    static_in: int  # identical prefix: cacheable if long enough and the service supports it
    dynamic_in: int
    out: int = 0
    reasoning_out: int = 0  # native reasoning tokens: billed as output
    batch: bool = False
    note: str = ""


def call_cost(c: Call, cache: bool) -> dict:
    n = I["breaks_per_day"] * c.share
    tin = c.static_in + c.dynamic_in
    if c.model == "embed":
        return {"in_tok": n * tin, "out_tok": 0.0, "usd_day": n * tin * I["embed_in"] / 1e6, "cached": False}
    pin, pout = price(c.model)
    disc = I["batch_discount"] if c.batch else 1.0
    cached = cache and not c.batch and c.static_in >= I["min_cacheable"]
    if cached:
        in_usd = (
            n * (c.static_in * I["cache_read_factor"] + c.dynamic_in)
            + I["cache_writes_per_day"] * c.static_in * (I["cache_write_factor"] - I["cache_read_factor"])
        ) * pin
    else:
        in_usd = n * tin * pin
    out = c.out + c.reasoning_out
    return {"in_tok": n * tin, "out_tok": n * out, "usd_day": (in_usd + n * out * pout) * disc / 1e6, "cached": cached}


# ---------------------------------------------------------------- Option A: Knowledge Bases
def option_a() -> list[Call]:
    q = I["a_share"] * I["a_questions"]
    calls = [
        Call("Embed the question (retrieve)", "embed", q, 0, I["tok_query"]),
        Call("RetrieveAndGenerate: answer with citations", "large", q, I["a_template"],
             I["tok_query"] + I["tok_break"] + retrieved() + I["a_history"], I["a_out"],
             note="template + query + break + 5 chunks + session history"),
    ]  # fmt: skip
    if I["a_query_reformulation"]:
        calls.append(Call("Query reformulation (decompose)", "large", q, 500, I["tok_query"] + I["a_history"], 100))
    return calls


# ---------------------------------------------------------------- Option B: Flows
def option_b() -> list[Call]:
    proposals = I["share_proposal_types"] * (1 - I["share_vague"])
    drafts = proposals * I["share_needs_message"]
    facts = I["tok_break"] + I["tok_trade"] + I["tok_ssi"]  # from Lambda nodes: no tokens to fetch
    return [
        Call("Prompt node: classify (JSON)", I["classify_model"], 1 + I["classify_retry_rate"], 1200,
             I["tok_break"] + 40, 60, note="type definitions + few-shot examples as fixed prefix"),
        Call("Prompt node: extract fields from email", "small", I["share_email"], 400, I["tok_email"], 150),
        Call("KB node: retrieve SOP chunks (embed query)", "embed", proposals, 0, I["tok_query"]),
        Call("Prompt node: propose resolution", "large", proposals, 1100, facts + retrieved(),
             I["tok_answer_out"], note="instructions + policy + schema fixed; facts + chunks vary"),
        Call("Prompt node: draft counterparty message", "large", drafts, 1100, facts + I["tok_answer_out"],
             I["tok_draft_out"]),
        Call("Batch inference: nightly quality judge", "large", drafts, 1000, 800, 150, batch=True,
             note="outside the flow; nobody waits for it"),
    ]  # fmt: skip


# ---------------------------------------------------------------- Option C: Agents
@dataclass
class AgentPath:
    name: str
    share: float
    # Each step: (observation tokens added before this step, visible output: action/answer text)
    steps: list[tuple[int, int]] = field(default_factory=list)
    kb_queries: int = 0


def option_c() -> list[AgentPath]:
    full = I["share_proposal_types"] * (1 - I["share_vague"])
    user_msg = I["tok_break"] + 40
    return [
        AgentPath("Full: get_trade, get_ssi, query KB, propose, draft, submit (confirm), resume", full, [
            (user_msg, 60),               # 1 plan -> action get_trade
            (I["tok_trade"], 60),         # 2 observe trade -> action get_ssi
            (I["tok_ssi"], 60),           # 3 observe SSI -> query KB
            (I["c_kb_out"], I["tok_answer_out"]),  # 4 observe KB answer -> propose
            (0, I["tok_draft_out"]),      # 5 draft message
            (0, 80),                      # 6 submit_for_approval (user confirmation: returns control)
            (30, 80),                     # 7 resume after analyst approves -> final response
        ], kb_queries=1),
        AgentPath("Short: get_trade, escalate", 1 - full, [
            (user_msg, 60),
            (I["tok_trade"], 120),        # observe trade -> answer: escalate with reason
        ]),
    ]  # fmt: skip


def agent_cost(p: AgentPath, cache: bool) -> dict:
    pin, pout = price("large")
    n = I["breaks_per_day"] * p.share
    prompt = I["c_static"]
    prev = 0
    in_tok = out_tok = in_usd = 0.0
    for k, (observation, visible) in enumerate(p.steps):
        prompt += observation
        in_tok += prompt
        if cache:
            read = I["c_static"] if k == 0 else prev
            in_usd += read * I["cache_read_factor"] + (prompt - read) * I["cache_write_factor"]
        else:
            in_usd += prompt
        written = I["c_rationale"] + visible
        out_tok += written + I["c_native_thinking"]
        prev = prompt
        prompt += written  # rationale + action stay in the scratchpad for the next step
    usd = in_usd * pin + out_tok * pout
    # Associated knowledge base: embed the query, then the KB response-generation call.
    kb_in = I["c_kb_template"] + I["tok_query"] + retrieved()
    usd += p.kb_queries * (I["tok_query"] * I["embed_in"] + kb_in * pin + I["c_kb_out"] * pout)
    in_tok += p.kb_queries * kb_in
    out_tok += p.kb_queries * I["c_kb_out"]
    if I["c_memory"]:  # summarise the session for memory at session end
        usd += 4000 * pin + 300 * pout
        in_tok += 4000
        out_tok += 300
    return {"in_tok": n * in_tok, "out_tok": n * out_tok, "usd_day": n * usd / 1e6, "steps": len(p.steps)}


def option_c_judge() -> Call:
    drafts = I["share_proposal_types"] * (1 - I["share_vague"]) * I["share_needs_message"]
    return Call("Batch inference: nightly quality judge", "large", drafts, 1000, 800, 150, batch=True)


# ---------------------------------------------------------------- totals
def summarise(day: dict) -> dict:
    month = day["usd_day"] * I["days_per_month"]
    return {
        "in_m": day["in_tok"] * I["days_per_month"] / 1e6,
        "out_m": day["out_tok"] * I["days_per_month"] / 1e6,
        "usd_month": month,
        "usd_year": month * 12,
        "usd_break": day["usd_day"] / I["breaks_per_day"],
        "inr_break": day["usd_day"] / I["breaks_per_day"] * I["usd_to_inr"],
        "inr_year": month * 12 * I["usd_to_inr"],
    }


def add(rows: list[dict]) -> dict:
    return {k: sum(r[k] for r in rows) for k in ("in_tok", "out_tok", "usd_day")}


def run(cache_b: bool = False, cache_c: bool = False) -> dict[str, dict]:
    a = add([call_cost(c, False) for c in option_a()])  # KB RetrieveAndGenerate: no cache control
    b = add([call_cost(c, cache_b) for c in option_b()])
    c = add([agent_cost(p, cache_c) for p in option_c()] + [call_cost(option_c_judge(), False)])
    return {"A": summarise(a), "B": summarise(b), "C": summarise(c)}


SENSITIVITY = [
    ("Base case (no prompt caching)", {}, {}),
    ("Prompt caching, where supported (B prompt nodes, C orchestration)", {}, {"cache_b": True, "cache_c": True}),
    ("KB returns 10 results, not 5", {"kb_results": 10}, {}),
    ("KB chunks 600 tokens, not 300 (e.g. hierarchical)", {"kb_chunk_tokens": 600}, {}),
    ("Volume +35% sustained (rebalance days, S)", {"breaks_per_day": 1620}, {}),
    ("A: query reformulation on", {"a_query_reformulation": True}, {}),
    ("A: 5 questions per break, not 3", {"a_questions": 5}, {}),
    ("B: classify on the large model", {"classify_model": "large"}, {}),
    ("C: rationale 300 tokens per step, not 150", {"c_rationale": 300}, {}),
    ("C: + native thinking 500 tokens per step", {"c_native_thinking": 500}, {}),
    ("C: session memory summary on", {"c_memory": True}, {}),
]


def with_inputs(changes: dict, **kw: bool) -> dict[str, dict]:
    saved = {k: I[k] for k in changes}
    I.update(changes)
    try:
        return run(**kw)
    finally:
        I.update(saved)


def main() -> None:
    m = I["days_per_month"]
    for label, calls in (("A", option_a()), ("B", option_b())):
        print(f"\n## Option {label} calls (no cache)")
        for c in calls:
            r = call_cost(c, False)
            n = I["breaks_per_day"] * c.share
            print(f"| {c.name} | {c.model} | {c.share:.0%} | {r['in_tok'] / n:,.0f} | {r['out_tok'] / n:,.0f} | "
                  f"${r['usd_day'] * m:,.2f} |")  # fmt: skip
    print("\n## Option C paths (no cache)")
    for p in option_c():
        r = agent_cost(p, False)
        n = I["breaks_per_day"] * p.share
        print(f"| {p.name} | {p.share:.0%} | {r['steps']} | {r['in_tok'] / n:,.0f} | {r['out_tok'] / n:,.0f} | "
              f"${r['usd_day'] * m:,.0f} |")  # fmt: skip
    j = call_cost(option_c_judge(), False)
    print(f"| + nightly judge (batch) | | | | | ${j['usd_day'] * m:,.0f} |")
    for kw, label in (({}, "no cache"), ({"cache_b": True, "cache_c": True}, "cache where supported")):
        print(f"\n## Totals ({label})")
        for k, v in run(**kw).items():
            print(f"| {k} | {v['in_m']:,.1f}M | {v['out_m']:,.1f}M | ${v['usd_month']:,.0f} | ${v['usd_year']:,.0f} | "
                  f"${v['usd_break']:.4f} | ₹{v['inr_break']:.2f} | ₹{v['inr_year'] / 1e5:,.1f} lakh |")  # fmt: skip
    print("\n## Sensitivity (USD per month)")
    for label, changes, kw in SENSITIVITY:
        r = with_inputs(changes, **kw)
        print(f"| {label} | ${r['A']['usd_month']:,.0f} | ${r['B']['usd_month']:,.0f} | ${r['C']['usd_month']:,.0f} |")
    ingest = I["kb_corpus_tokens"] * (1 + I["kb_overlap"])
    print(f"\n## One-off: KB ingestion embeddings {ingest:,.0f} tokens = ${ingest * I['embed_in'] / 1e6:.4f} per full sync")
    print("\n## Pilot (SSI + allocation, one day-shift team ~600 breaks/day, 40 days)")
    r = with_inputs({"breaks_per_day": 600, "share_proposal_types": 0.48})
    for k in ("A", "B", "C"):
        usd = r[k]["usd_month"] * 40 / m
        print(f"| {k} | ${r[k]['usd_month']:,.0f}/month | ${usd:,.0f} | ₹{usd * I['usd_to_inr'] / 1e5:,.2f} lakh |")


if __name__ == "__main__":
    main()
