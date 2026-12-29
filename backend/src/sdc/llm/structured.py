"""Call the LLM and get back a validated Pydantic object, retrying on invalid JSON (2.1)."""

import re
from dataclasses import asdict, dataclass

from pydantic import BaseModel, ValidationError

from sdc.llm.client import LLMClient
from sdc.observability.logging import log_event


class StructuredOutputError(RuntimeError):
    pass


@dataclass
class Usage:
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0


_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def _extract_json(text: str) -> str:
    text = _FENCE.sub("", text.strip())
    start, end = text.find("{"), text.rfind("}")
    return text[start : end + 1] if start != -1 and end > start else text


def structured_call[T: BaseModel](
    llm: LLMClient,
    system: str,
    user: str,
    model_cls: type[T],
    *,
    max_retries: int = 2,
    step: str = "llm",
) -> tuple[T, Usage]:
    """Return ``(parsed_object, usage)``. Raises StructuredOutputError after max_retries."""
    usage = Usage()
    prompt = user
    last_error: Exception | None = None
    for _ in range(max_retries + 1):
        resp = llm.converse(system, prompt)
        usage.calls += 1
        usage.input_tokens += resp.input_tokens
        usage.output_tokens += resp.output_tokens
        try:
            result = model_cls.model_validate_json(_extract_json(resp.text))
        except ValidationError as exc:
            last_error = exc
            prompt = (
                f"{user}\n\nYour previous reply was not valid: {exc.errors()[:3]}. "
                "Reply with ONLY a JSON object that matches the schema."
            )
            continue
        # TODO(sprint-2): convert tokens to cost per call using the model's price card.
        log_event("llm_call", step=step, **asdict(usage))
        return result, usage
    log_event("llm_call_failed", step=step, **asdict(usage))
    raise StructuredOutputError(
        f"{step}: no valid output after {usage.calls} calls"
    ) from last_error
