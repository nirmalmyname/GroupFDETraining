"""Deterministic PII / confidential-data masking.

Account numbers must never appear in logs, traces or outbound drafts (increment 3.7).
Bedrock Guardrails are added on top of this in Sprint 3 - this layer stays as a cheap backstop.
"""

import re

# Synthetic account format (ACCT-12345678) plus any long digit run that looks like an account.
_ACCOUNT_PATTERNS = [
    re.compile(r"\bACCT-\d{4,}\b"),
    re.compile(r"\b\d{8,}\b"),
]


def mask_account(value: str, keep: int = 4) -> str:
    """``ACCT-11112222`` -> ``****2222``."""
    digits = re.sub(r"\D", "", value)
    return "****" + digits[-keep:] if digits else "****"


def redact_text(text: str) -> str:
    """Mask every account-number-like token in free text."""
    for pattern in _ACCOUNT_PATTERNS:
        text = pattern.sub(lambda m: mask_account(m.group(0)), text)
    return text
