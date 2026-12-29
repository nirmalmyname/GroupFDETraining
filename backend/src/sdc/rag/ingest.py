"""Split SOP Markdown into section-level chunks that carry their own citation (doc + section).

TODO(sprint-2.3): upload ``data/sops`` to S3 and sync a Bedrock Knowledge Base; keep this local
chunker for the KB-vs-LangChain comparison (2.4) and for offline tests.
"""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Chunk:
    doc_id: str  # e.g. "SOP-001"
    title: str  # e.g. "SOP-001 SSI mismatch"
    section: str  # e.g. "2. Steps"
    text: str


def chunk_markdown(markdown: str, fallback_id: str) -> list[Chunk]:
    title = fallback_id
    chunks: list[Chunk] = []
    section, lines = "Overview", []

    def flush() -> None:
        body = "\n".join(lines).strip()
        if body:
            chunks.append(Chunk(title.split()[0], title, section, body))

    for line in markdown.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            flush()
            section, lines = line[3:].strip(), []
        else:
            lines.append(line)
    flush()
    return chunks


def load_sop_chunks(sop_dir: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted(sop_dir.glob("*.md")):
        chunks.extend(chunk_markdown(path.read_text(encoding="utf-8"), path.stem))
    return chunks
