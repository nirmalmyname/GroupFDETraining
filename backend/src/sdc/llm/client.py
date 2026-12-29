"""LLM clients behind one small interface.

* ``BedrockConverseClient`` - Amazon Bedrock Converse API (increment 1.0 / 2.1).
* ``FakeLLM`` - deterministic, offline stand-in so the API, agent and tests run without AWS.
"""

import re
from dataclasses import dataclass
from typing import Protocol

from sdc.config import Settings


@dataclass(frozen=True)
class LLMResponse:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0


class LLMClient(Protocol):
    def converse(self, system: str, user: str) -> LLMResponse: ...


class BedrockConverseClient:
    def __init__(self, model_id: str, region: str, max_tokens: int = 1024) -> None:
        import boto3  # imported lazily so offline runs don't need AWS config

        if not model_id:
            raise ValueError("SDC_BEDROCK_MODEL_ID must be set when SDC_LLM_PROVIDER=bedrock")
        self._client = boto3.client("bedrock-runtime", region_name=region)
        self._model_id = model_id
        self._max_tokens = max_tokens

    def converse(self, system: str, user: str) -> LLMResponse:
        resp = self._client.converse(
            modelId=self._model_id,
            system=[{"text": system}],
            messages=[{"role": "user", "content": [{"text": user}]}],
            inferenceConfig={"maxTokens": self._max_tokens, "temperature": 0},
        )
        text = "".join(c.get("text", "") for c in resp["output"]["message"]["content"])
        usage = resp.get("usage", {})
        return LLMResponse(text, usage.get("inputTokens", 0), usage.get("outputTokens", 0))


# Ordered: first match wins. Mirrors the six break types in the brief.
_KEYWORDS: list[tuple[str, tuple[str, ...]]] = [
    ("ssi_mismatch", ("ssi", "settlement instruction", "custodian account")),
    ("missing_or_wrong_allocation", ("allocation", "allocate")),
    ("corporate_action_impact", ("corporate action", "split", "dividend", "merger")),
    ("price_or_quantity_mismatch", ("price", "quantity")),
    ("unmatched_confirmation", ("affirm", "unmatched", "not confirmed")),
    ("insufficient_securities", ("insufficient", "short", "lacks stock")),
]


class FakeLLM:
    """Keyword-based responder. Good enough to exercise the graph; NOT a baseline for evals."""

    def converse(self, system: str, user: str) -> LLMResponse:
        if "TASK: TRIAGE" in system:
            return LLMResponse(self._triage(user))
        if "TASK: DRAFT" in system:
            return LLMResponse(self._draft(user))
        return LLMResponse('{"answer": "FakeLLM has no handler for this prompt"}')

    @staticmethod
    def _triage(user: str) -> str:
        # Only classify on the break description, not on the instructions around it.
        match = re.search(r"<break>(.*?)</break>", user, re.DOTALL)
        text = (match.group(1) if match else user).lower()
        for break_type, words in _KEYWORDS:
            if any(w in text for w in words):
                severity = "high" if break_type == "ssi_mismatch" else "medium"
                return (
                    f'{{"break_type": "{break_type}", "severity": "{severity}", '
                    f'"missing_fields": [], "next_step": "Follow the SOP for {break_type}", '
                    f'"confidence": 0.85}}'
                )
        return (
            '{"break_type": "unknown", "severity": "medium", "missing_fields": ["description"], '
            '"next_step": "Escalate to a senior analyst", "confidence": 0.3}'
        )

    @staticmethod
    def _draft(user: str) -> str:
        trade = re.search(r"TRD-\d+", user)
        trade_id = trade.group(0) if trade else "the trade"
        return (
            '{"resolution": "Ask the counterparty to correct their record per the cited SOP.", '
            f'"draft_message": "Dear colleague, regarding {trade_id}: our records differ from '
            "yours. Please review and confirm the details so the trade can settle on time. "
            'Kind regards, Northbridge Settlements"}'
        )


def get_llm(settings: Settings) -> LLMClient:
    if settings.llm_provider == "bedrock":
        return BedrockConverseClient(settings.bedrock_model_id, settings.aws_region)
    return FakeLLM()
