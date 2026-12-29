"""Thin application service between HTTP and the LangGraph agent."""

from uuid import uuid4

from langgraph.types import Command

from sdc.agent.deps import AgentDeps, build_deps
from sdc.agent.graph import build_graph, run_config
from sdc.api.schemas import RunView
from sdc.config import Settings
from sdc.domain.models import BreakStatus, Decision


class NotFoundError(LookupError):
    pass


class ConflictError(RuntimeError):
    pass


class CopilotService:
    def __init__(self, settings: Settings, deps: AgentDeps | None = None) -> None:
        self.deps = deps or build_deps(settings)
        self.graph = build_graph(self.deps)
        self._threads: dict[str, str] = {}  # break_id -> latest thread_id

    def _require_break(self, break_id: str) -> None:
        if self.deps.store.get_break(break_id) is None:
            raise NotFoundError(break_id)

    def triage(self, break_id: str) -> RunView:
        """Run the agent until it pauses for approval (or finishes, e.g. on escalation)."""
        self._require_break(break_id)
        if self.deps.store.get_break(break_id).status == BreakStatus.AWAITING_APPROVAL:
            raise ConflictError(f"{break_id} is already awaiting approval")
        thread_id = f"{break_id}:{uuid4().hex[:8]}"
        self._threads[break_id] = thread_id
        self.graph.invoke({"break_id": break_id}, run_config(thread_id, self.deps))
        return self.view(break_id)

    def decide(self, break_id: str, decision: Decision) -> RunView:
        """Resume the paused graph with the analyst's decision."""
        self._require_break(break_id)
        thread_id = self._threads.get(break_id)
        config = run_config(thread_id, self.deps) if thread_id else None
        if config is None or "approve" not in self.graph.get_state(config).next:
            raise ConflictError(f"{break_id} has no proposal awaiting approval")
        if decision.action == "edit" and not decision.edited_message:
            raise ValueError("edited_message is required when action is 'edit'")
        self.graph.invoke(Command(resume=decision.model_dump(mode="json")), config)
        return self.view(break_id)

    def view(self, break_id: str) -> RunView:
        self._require_break(break_id)
        thread_id = self._threads.get(break_id)
        brk = self.deps.store.get_break(break_id)
        if thread_id is None:
            return RunView(break_id=break_id, thread_id="", status=brk.status)
        values = self.graph.get_state(run_config(thread_id, self.deps)).values
        status = BreakStatus(values.get("status", brk.status))
        self.deps.store.set_status(break_id, status)
        return RunView(
            break_id=break_id,
            thread_id=thread_id,
            status=status,
            triage=values.get("triage"),
            proposal=values.get("proposal"),
            outcome=values.get("outcome"),
            audit=values.get("audit", []),
        )
