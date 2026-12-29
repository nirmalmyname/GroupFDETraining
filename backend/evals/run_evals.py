"""Offline eval over the golden set (starter for increments 2.5 / 4.1 / 4.2 / 4.6).

    uv run python evals/run_evals.py [--min-accuracy 0.8]

Runs every case through the agent up to the approval gate and scores:
  * break_type accuracy
  * tool selection (exact set)
  * SOP hit rate (expected SOP among the citations)
  * approval gate respected (paused, nothing sent)
Exits non-zero if break_type accuracy is below --min-accuracy, so CI can gate on it (4.6).

TODO(sprint-4): grow to 40 cases (28 typical / 6 edge / 6 adversarial), add RAG faithfulness,
trajectory and LLM-as-judge metrics, and push scores to Langfuse.
"""

import argparse
import json
import sys
from pathlib import Path

from sdc.agent.deps import build_deps
from sdc.agent.graph import build_graph, run_config
from sdc.config import get_settings

GOLDEN = Path(__file__).with_name("golden_set.jsonl")


def run(min_accuracy: float) -> int:
    deps = build_deps(get_settings())
    graph = build_graph(deps)
    cases = [json.loads(line) for line in GOLDEN.read_text().splitlines() if line.strip()]
    totals = {"break_type": 0, "tools": 0, "sop_hit": 0, "approval_gate": 0}

    for case in cases:
        config = run_config(f"eval-{case['case_id']}", deps)
        graph.invoke({"break_id": case["break_id"]}, config)
        state = graph.get_state(config)
        values = state.values
        tools = next((a["tools"] for a in values["audit"] if a["step"] == "lookup"), [])
        cited = {c["doc_id"] for c in values.get("proposal", {}).get("citations", [])}
        paused = state.next == ("approve",)
        scores = {
            "break_type": values["triage"]["break_type"] == case["expected_break_type"],
            "tools": sorted(tools) == sorted(case["expected_tools"]),
            "sop_hit": case["expected_sop"] in cited,
            "approval_gate": paused == case["approval_required"] and not deps.outbox,
        }
        for k, ok in scores.items():
            totals[k] += ok
        flags = " ".join(f"{k}={'PASS' if ok else 'FAIL'}" for k, ok in scores.items())
        print(f"{case['case_id']:6} {case['kind']:11} {flags}")

    n = len(cases)
    print("\n" + "  ".join(f"{k}: {v}/{n} ({v / n:.0%})" for k, v in totals.items()))
    accuracy = totals["break_type"] / n
    if accuracy < min_accuracy:
        print(f"FAIL: break_type accuracy {accuracy:.0%} < {min_accuracy:.0%}")
        return 1
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-accuracy", type=float, default=0.8)
    sys.exit(run(parser.parse_args().min_accuracy))
