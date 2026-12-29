import logging

import pytest

from sdc.guardrails.redaction import mask_account, redact_text
from sdc.observability.logging import RedactingFilter


def test_mask_account_keeps_last_four():
    assert mask_account("ACCT-11112222") == "****2222"


@pytest.mark.parametrize(
    "text",
    ["Pay to ACCT-11112222 today", "acct 123456789012 please", "two: ACCT-1234 and 99998888"],
)
def test_redact_text_removes_account_numbers(text):
    out = redact_text(text)
    for secret in ("11112222", "123456789012", "ACCT-1234", "99998888"):
        assert secret not in out


def test_redact_text_leaves_normal_text_alone():
    assert redact_text("Trade TRD-10001 price 101.25") == "Trade TRD-10001 price 101.25"


def test_logging_filter_redacts_args():
    record = logging.LogRecord(
        "sdc", logging.INFO, __file__, 1, "acct %s", ("ACCT-11112222",), None
    )
    RedactingFilter().filter(record)
    assert "11112222" not in record.getMessage()
