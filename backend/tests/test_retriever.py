from sdc.config import REPO_ROOT
from sdc.rag.ingest import chunk_markdown
from sdc.rag.retriever import LocalKeywordRetriever


def test_chunk_markdown_splits_by_section_and_keeps_doc_id():
    md = "# SOP-123 Title\n\n## 1. Scope\nscope text\n\n## 2. Steps\nstep text\n"
    chunks = chunk_markdown(md, "fallback")
    assert [(c.doc_id, c.section) for c in chunks] == [
        ("SOP-123", "1. Scope"),
        ("SOP-123", "2. Steps"),
    ]


def test_retrieve_cites_ssi_sop_for_ssi_question():
    retriever = LocalKeywordRetriever(REPO_ROOT / "data" / "sops")
    hits = retriever.retrieve("counterparty SSI custodian account mismatch")
    assert hits, "expected at least one citation"
    assert hits[0].doc_id == "SOP-001"
    assert hits[0].section


def test_retrieve_empty_query_returns_nothing():
    assert LocalKeywordRetriever(REPO_ROOT / "data" / "sops").retrieve("the and of") == []
