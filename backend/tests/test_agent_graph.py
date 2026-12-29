from langgraph.types import Command

from sdc.agent.graph import build_graph, run_config
from sdc.domain.models import Decision
from sdc.llm.client import LLMResponse


def _start(deps, break_id="BRK-0001", thread="t1"):
    graph = build_graph(deps)
    config = run_config(thread, deps)
    graph.invoke({"break_id": break_id}, config)
    return graph, config


def _resume(graph, config, **decision):
    graph.invoke(Command(resume=Decision(**decision).model_dump()), config)
    return graph.get_state(config).values


def test_graph_pauses_for_approval_before_any_action(deps):
    graph, config = _start(deps)
    state = graph.get_state(config)
    assert state.next == ("approve",)
    assert state.values["status"] == "awaiting_approval"
    assert state.values["proposal"]["citations"], "proposal must cite an SOP"
    assert deps.outbox == []  # nothing sent before a human approves


def test_approve_path_sends_draft(deps):
    graph, config = _start(deps)
    values = _resume(graph, config, action="approve", reviewer="analyst1")
    assert values["status"] == "resolved"
    assert len(deps.outbox) == 1
    assert [a["step"] for a in values["audit"]][-3:] == ["approve", "act", "log"]


def test_edit_path_sends_edited_message(deps):
    graph, config = _start(deps)
    _resume(graph, config, action="edit", reviewer="analyst1", edited_message="Edited text")
    assert deps.outbox[0]["message"] == "Edited text"


def test_reject_path_sends_nothing(deps):
    graph, config = _start(deps)
    values = _resume(graph, config, action="reject", reviewer="analyst1", comment="wrong SOP")
    assert values["status"] == "rejected"
    assert deps.outbox == []


def test_low_confidence_escalates_without_proposal(deps):
    class UnsureLLM:
        def converse(self, system, user):
            return LLMResponse(
                '{"break_type": "ssi_mismatch", "severity": "low", "missing_fields": [], '
                '"next_step": "?", "confidence": 0.2}'
            )

    deps.llm = UnsureLLM()
    graph, config = _start(deps)
    values = graph.get_state(config).values
    assert graph.get_state(config).next == ()
    assert values["status"] == "escalated"
    assert "proposal" not in values


def test_all_sample_breaks_reach_a_controlled_stop(deps):
    graph = build_graph(deps)
    for brk in deps.store.list_breaks():
        config = run_config(brk.break_id, deps)
        graph.invoke({"break_id": brk.break_id}, config)
        state = graph.get_state(config)
        assert state.next in (("approve",), ()), brk.break_id
