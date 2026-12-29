"""Langfuse tracing hook (Sprint 4, increment 4.3).

TODO(sprint-4): add the ``langfuse`` dependency, read LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY
and LANGFUSE_HOST from Secrets Manager or env, and return a LangChain/LangGraph callback handler
so every agent run is traced with cost and latency. Route traces through sdc.guardrails.redaction.
"""

from typing import Any


def get_callback_handler() -> Any | None:
    """Return a tracing callback handler, or ``None`` while tracing is not configured."""
    return None
