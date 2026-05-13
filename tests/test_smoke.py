"""Smoke tests to verify your setup is working.

Run with: pytest tests/test_smoke.py -v
"""

from __future__ import annotations

import pytest


def test_imports():
    """All top-level modules import cleanly."""
    from findocs import config  # noqa: F401
    from findocs.chunking import fixed  # noqa: F401
    from findocs.data import download, parse  # noqa: F401
    from findocs.embed import openai_embed  # noqa: F401
    from findocs.eval import metrics  # noqa: F401
    from findocs.generate import answerer  # noqa: F401
    from findocs.retrieve import retriever  # noqa: F401
    from findocs.store import qdrant_store  # noqa: F401


def test_settings_load():
    """Settings load from .env without error.

    Skips if .env isn't filled in yet — that's expected before setup.
    """
    try:
        from findocs.config import get_settings

        get_settings()
    except Exception as exc:
        pytest.skip(f"Settings not configured yet: {exc}")


def test_fixed_chunker_basic():
    """Fixed chunker produces reasonable output on a small input."""
    from findocs.chunking.fixed import chunk_fixed
    from findocs.data.parse import ParsedFiling

    text = " ".join([f"Sentence {i}." for i in range(200)])
    filing = ParsedFiling(
        ticker="TEST",
        fiscal_year=2024,
        accession_number="test",
        sections={"Item 1 - Business": text},
        raw_text=text,
    )
    chunks = chunk_fixed(filing, chunk_tokens=100, overlap_tokens=10)
    assert len(chunks) > 1
    assert all(c.ticker == "TEST" for c in chunks)
    assert all(c.section == "Item 1 - Business" for c in chunks)
    assert all(len(c.text) > 0 for c in chunks)


def test_qa_set_example_parseable():
    """Example eval set file parses as JSONL."""
    import json
    from pathlib import Path

    path = Path("eval/qa_set.example.jsonl")
    if not path.exists():
        pytest.skip("Example eval set not present")
    for line in path.read_text().splitlines():
        item = json.loads(line)
        assert "question" in item
        assert "expected_citations" in item
        assert "category" in item


def test_section_chunker_unimplemented_with_helpful_error():
    """Section chunker raises NotImplementedError with a real message."""
    from findocs.chunking.section import chunk_section_aware
    from findocs.data.parse import ParsedFiling

    filing = ParsedFiling(ticker="T", fiscal_year=2024, accession_number="", sections={"Item 1 - Business": "x"}, raw_text="x")
    with pytest.raises(NotImplementedError) as exc:
        chunk_section_aware(filing)
    assert "Implement" in str(exc.value)
