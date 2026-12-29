"""LangGraph agent v1 (increment 2.6).

intake -> classify -> extract -> retrieve_sop -> lookup
lookup -> propose -> approve (INTERRUPT) -> act -> log      (approve / edit)
                                         -> log             (reject)
lookup -> escalate -> log                                   (unknown, low confidence, no SOP)
"""

from functools import partial

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from sdc.agent.deps import AgentDeps
from sdc.agent.nodes.act import act, escalate, route_after_lookup
from sdc.agent.nodes.approval import approve, route_after_approval
from sdc.agent.nodes.classify import classify
from sdc.agent.nodes.extract import extract
from sdc.agent.nodes.intake import intake
from sdc.agent.nodes.log import log_decision
from sdc.agent.nodes.lookup import lookup
from sdc.agent.nodes.propose import propose
from sdc.agent.nodes.retrieve import retrieve_sop
from sdc.agent.state import AgentState


def build_graph(
    deps: AgentDeps, checkpointer: BaseCheckpointSaver | None = None
) -> CompiledStateGraph:
    g = StateGraph(AgentState)
    nodes = {
        "intake": intake,
        "classify": classify,
        "extract": extract,
        "retrieve_sop": retrieve_sop,
        "lookup": lookup,
        "propose": propose,
        "approve": approve,
        "act": act,
        "escalate": escalate,
        "log": log_decision,
    }
    for name, fn in nodes.items():
        g.add_node(name, partial(fn, deps=deps))

    g.add_edge(START, "intake")
    g.add_edge("intake", "classify")
    g.add_edge("classify", "extract")
    g.add_edge("extract", "retrieve_sop")
    g.add_edge("retrieve_sop", "lookup")
    g.add_conditional_edges(
        "lookup", partial(route_after_lookup, deps=deps), ["propose", "escalate"]
    )
    g.add_edge("propose", "approve")
    g.add_conditional_edges("approve", route_after_approval, ["act", "log"])
    g.add_edge("act", "log")
    g.add_edge("escalate", "log")
    g.add_edge("log", END)

    # TODO(sprint-3.1): swap InMemorySaver for a durable checkpointer / AgentCore Memory.
    return g.compile(checkpointer=checkpointer or InMemorySaver())


def run_config(thread_id: str, deps: AgentDeps) -> dict:
    """Per-run config: thread id for the checkpointer and the step budget."""
    return {"configurable": {"thread_id": thread_id}, "recursion_limit": deps.settings.step_budget}
