"""Everything the graph's nodes need, injected once so tests can swap in fakes."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from sdc.agent.tools import LocalToolClient, ToolClient
from sdc.config import Settings
from sdc.domain.repository import DataStore
from sdc.llm.client import LLMClient, get_llm
from sdc.rag.retriever import Retriever, get_retriever


@dataclass
class AgentDeps:
    settings: Settings
    store: DataStore
    llm: LLMClient
    retriever: Retriever
    tools: ToolClient
    # Simulated outbound channel. TODO(sprint-3): replace with ops console / email integration.
    outbox: list[dict[str, Any]] = field(default_factory=list)


def build_deps(settings: Settings) -> AgentDeps:
    store = DataStore(settings.data_dir)
    return AgentDeps(
        settings=settings,
        store=store,
        llm=get_llm(settings),
        retriever=get_retriever(settings),
        tools=LocalToolClient(store),
    )


def audit(step: str, **details: Any) -> dict[str, Any]:
    return {"step": step, "at": datetime.now(UTC).isoformat(), **details}
