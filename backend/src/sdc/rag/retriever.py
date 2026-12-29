"""SOP retrieval with citations. Every hit names its document and section (increment 2.3)."""

import re
from pathlib import Path
from typing import Protocol

from sdc.config import Settings
from sdc.domain.models import Citation
from sdc.rag.ingest import Chunk, load_sop_chunks

_WORD = re.compile(r"[a-z0-9]+")
_STOP = {"the", "a", "an", "and", "or", "of", "to", "for", "is", "in", "on", "our", "with", "by"}


def _tokens(text: str) -> set[str]:
    return {t for t in _WORD.findall(text.lower()) if t not in _STOP}


class Retriever(Protocol):
    def retrieve(self, query: str, k: int = 3) -> list[Citation]: ...


class LocalKeywordRetriever:
    """Token-overlap search over local SOP chunks. Offline baseline only - not production RAG."""

    def __init__(self, sop_dir: Path) -> None:
        self._chunks: list[Chunk] = load_sop_chunks(sop_dir)
        self._index = [_tokens(f"{c.title} {c.section} {c.text}") for c in self._chunks]

    def retrieve(self, query: str, k: int = 3) -> list[Citation]:
        q = _tokens(query)
        if not q:
            return []
        scored = [
            (len(q & toks) / len(q), chunk)
            for chunk, toks in zip(self._chunks, self._index, strict=True)
        ]
        scored = [s for s in scored if s[0] > 0]
        scored.sort(key=lambda s: s[0], reverse=True)
        return [
            Citation(doc_id=c.doc_id, section=c.section, snippet=c.text[:300], score=round(s, 3))
            for s, c in scored[:k]
        ]


class BedrockKnowledgeBaseRetriever:
    """Bedrock Knowledge Base ``Retrieve`` API. Wire up in Sprint 2.3."""

    def __init__(self, knowledge_base_id: str, region: str) -> None:
        import boto3

        if not knowledge_base_id:
            raise ValueError("SDC_KNOWLEDGE_BASE_ID must be set when SDC_RETRIEVER=bedrock_kb")
        self._client = boto3.client("bedrock-agent-runtime", region_name=region)
        self._kb_id = knowledge_base_id

    def retrieve(self, query: str, k: int = 3) -> list[Citation]:
        resp = self._client.retrieve(
            knowledgeBaseId=self._kb_id,
            retrievalQuery={"text": query},
            retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": k}},
        )
        out: list[Citation] = []
        for r in resp.get("retrievalResults", []):
            uri = r.get("location", {}).get("s3Location", {}).get("uri", "unknown")
            # TODO(sprint-2.3): store the section heading as chunk metadata and read it here.
            out.append(
                Citation(
                    doc_id=uri.rsplit("/", 1)[-1],
                    section=str(r.get("metadata", {}).get("section", "")),
                    snippet=r["content"]["text"][:300],
                    score=float(r.get("score", 0.0)),
                )
            )
        return out


def get_retriever(settings: Settings) -> Retriever:
    if settings.retriever == "bedrock_kb":
        return BedrockKnowledgeBaseRetriever(settings.knowledge_base_id, settings.aws_region)
    return LocalKeywordRetriever(settings.data_dir / "sops")
