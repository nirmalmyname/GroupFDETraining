import pytest

from sdc.domain.models import BreakType, TriageResult
from sdc.llm.client import LLMResponse
from sdc.llm.structured import StructuredOutputError, structured_call

VALID = (
    '{"break_type": "ssi_mismatch", "severity": "high", "missing_fields": [], '
    '"next_step": "check SSI", "confidence": 0.9}'
)


class ScriptedLLM:
    """Returns the scripted replies in order; records every prompt it receives."""

    def __init__(self, *replies: str) -> None:
        self.replies = list(replies)
        self.prompts: list[str] = []

    def converse(self, system: str, user: str) -> LLMResponse:
        self.prompts.append(user)
        return LLMResponse(self.replies.pop(0), input_tokens=10, output_tokens=5)


def test_parses_json_inside_code_fence():
    llm = ScriptedLLM(f"```json\n{VALID}\n```")
    result, usage = structured_call(llm, "sys", "user", TriageResult)
    assert result.break_type is BreakType.SSI_MISMATCH
    assert usage.calls == 1


def test_retries_on_invalid_output_and_counts_tokens():
    llm = ScriptedLLM("not json", '{"break_type": "nope"}', VALID)
    result, usage = structured_call(llm, "sys", "user", TriageResult, max_retries=2)
    assert result.confidence == 0.9
    assert usage.calls == 3
    assert usage.input_tokens == 30
    assert "not valid" in llm.prompts[1]


def test_gives_up_after_max_retries():
    llm = ScriptedLLM("bad", "bad")
    with pytest.raises(StructuredOutputError):
        structured_call(llm, "sys", "user", TriageResult, max_retries=1)
