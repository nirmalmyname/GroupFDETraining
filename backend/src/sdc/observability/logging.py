"""Structured logging with a redaction filter so account numbers never reach the logs."""

import json
import logging
from typing import Any

from sdc.guardrails.redaction import redact_text

logger = logging.getLogger("sdc")


class RedactingFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = redact_text(record.getMessage())
        record.args = None
        return True


def configure_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.addFilter(RedactingFilter())
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    root = logging.getLogger("sdc")
    root.handlers[:] = [handler]
    root.setLevel(level)


def log_event(event: str, **fields: Any) -> None:
    """Emit one JSON audit/telemetry line. Fields are redacted by the handler filter."""
    logger.info(json.dumps({"event": event, **fields}, default=str))
