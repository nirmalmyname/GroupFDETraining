from datetime import date

import pytest

from sdc.integrations.settlement_batch import (
    SettlementInstruction,
    mock_core_respond,
    read_batch_file,
    read_response_file,
    write_batch_file,
)


def _ins(iid: str, action: str = "AMEND_SSI") -> SettlementInstruction:
    return SettlementInstruction(
        instruction_id=iid, trade_id="TRD-10001", action=action, approved_by="analyst1"
    )


def test_round_trip_through_mock_core(tmp_path):
    batch = write_batch_file(
        [_ins("I-1"), _ins("I-2", "HOLD")], tmp_path / "out", date(2026, 12, 28), "B1"
    )
    assert read_batch_file(batch) == [_ins("I-1"), _ins("I-2", "HOLD")]

    response = read_response_file(mock_core_respond(batch, tmp_path / "in"))
    assert [(r.instruction_id, r.status) for r in response] == [
        ("I-1", "ACCEPTED"),
        ("I-2", "REJECTED"),
    ]


def test_rejects_delimiter_injection(tmp_path):
    bad = SettlementInstruction(
        instruction_id="I-1|INS|X", trade_id="T", action="RELEASE", approved_by="a"
    )
    with pytest.raises(ValueError, match="delimiter"):
        write_batch_file([bad], tmp_path, date(2026, 12, 28), "B1")


def test_detects_trailer_count_mismatch(tmp_path):
    path = tmp_path / "bad.dat"
    path.write_text("HDR|B1|20261228\nINS|I-1|T|RELEASE|a\nTRL|2\n")
    with pytest.raises(ValueError, match="trailer"):
        read_batch_file(path)


def test_instruction_requires_an_approver():
    with pytest.raises(ValueError):
        SettlementInstruction(instruction_id="I", trade_id="T", action="RELEASE", approved_by="")
