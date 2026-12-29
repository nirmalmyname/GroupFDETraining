"""Legacy Settlement Core integration via batch files (increment 3.4).

Settlement Core has no API: it accepts a flat file at cut-off (18:00 IST) and returns a response
file later. This module owns the file format, so nothing else writes to the core.

Batch file (pipe-delimited):
    HDR|<batch_id>|<YYYYMMDD>
    INS|<instruction_id>|<trade_id>|<action>|<approved_by>
    TRL|<record_count>
Response file:
    <instruction_id>|ACCEPTED or REJECTED|<reason>

TODO(sprint-3.4): write to the S3 drop folder (KMS-encrypted) instead of the local filesystem.
"""

from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field


class SettlementInstruction(BaseModel):
    instruction_id: str
    trade_id: str
    action: Literal["AMEND_SSI", "RELEASE", "HOLD"]
    approved_by: str = Field(min_length=1)  # no autonomous writes to the core


class ResponseRecord(BaseModel):
    instruction_id: str
    status: Literal["ACCEPTED", "REJECTED"]
    reason: str = ""


def _clean(value: str) -> str:
    if "|" in value or "\n" in value:
        raise ValueError(f"Field contains a delimiter: {value!r}")
    return value


def write_batch_file(
    instructions: list[SettlementInstruction], out_dir: Path, batch_date: date, batch_id: str
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"SDC_{batch_date:%Y%m%d}_{_clean(batch_id)}.dat"
    lines = [f"HDR|{batch_id}|{batch_date:%Y%m%d}"]
    for ins in instructions:
        fields = [ins.instruction_id, ins.trade_id, ins.action, ins.approved_by]
        lines.append("INS|" + "|".join(_clean(f) for f in fields))
    lines.append(f"TRL|{len(instructions)}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def read_batch_file(path: Path) -> list[SettlementInstruction]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or not lines[0].startswith("HDR|") or not lines[-1].startswith("TRL|"):
        raise ValueError("Malformed batch file: missing header or trailer")
    body = [ln.split("|") for ln in lines[1:-1]]
    if int(lines[-1].split("|")[1]) != len(body):
        raise ValueError("Malformed batch file: trailer count mismatch")
    return [
        SettlementInstruction(instruction_id=p[1], trade_id=p[2], action=p[3], approved_by=p[4])
        for p in body
    ]


def read_response_file(path: Path) -> list[ResponseRecord]:
    records = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            iid, status, *reason = line.split("|")
            records.append(
                ResponseRecord(instruction_id=iid, status=status, reason="|".join(reason))
            )
    return records


def mock_core_respond(batch_path: Path, response_dir: Path) -> Path:
    """Stand-in for Settlement Core: accept everything except HOLD. For tests and demos only."""
    response_dir.mkdir(parents=True, exist_ok=True)
    out = response_dir / batch_path.name.replace(".dat", ".rsp")
    rows = [
        f"{i.instruction_id}|REJECTED|HOLD not supported by mock"
        if i.action == "HOLD"
        else f"{i.instruction_id}|ACCEPTED|"
        for i in read_batch_file(batch_path)
    ]
    out.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return out
