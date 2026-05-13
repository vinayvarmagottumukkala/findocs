"""Fixed-size chunking with token overlap.

This is the simplest baseline. We split on token boundaries (using tiktoken's
cl100k_base, which matches OpenAI's embedding tokenizer) so chunks fit
predictably within the model's context window.
"""

from __future__ import annotations

import tiktoken

from findocs.chunking.types import Chunk
from findocs.data.parse import ParsedFiling

_ENCODER = tiktoken.get_encoding("cl100k_base")

DEFAULT_CHUNK_TOKENS = 512
DEFAULT_OVERLAP_TOKENS = 50


def chunk_fixed(
    filing: ParsedFiling,
    chunk_tokens: int = DEFAULT_CHUNK_TOKENS,
    overlap_tokens: int = DEFAULT_OVERLAP_TOKENS,
) -> list[Chunk]:
    """Split each section into fixed-size token chunks with overlap.

    We chunk per-section so a chunk's `section` field is always meaningful.
    """
    if overlap_tokens >= chunk_tokens:
        raise ValueError("overlap_tokens must be smaller than chunk_tokens")

    out: list[Chunk] = []
    global_idx = 0
    for section_name, section_text in filing.sections.items():
        section_chunks = _split_section(section_text, chunk_tokens, overlap_tokens)
        for i, (text, char_start, char_end) in enumerate(section_chunks):
            out.append(
                Chunk(
                    text=text,
                    ticker=filing.ticker,
                    fiscal_year=filing.fiscal_year,
                    section=section_name,
                    chunk_index=global_idx,
                    char_start=char_start,
                    char_end=char_end,
                    extra={"strategy": "fixed", "section_chunk_index": i},
                )
            )
            global_idx += 1
    return out


def _split_section(
    text: str, chunk_tokens: int, overlap_tokens: int
) -> list[tuple[str, int, int]]:
    """Return list of (chunk_text, char_start, char_end)."""
    tokens = _ENCODER.encode(text)
    if not tokens:
        return []

    step = chunk_tokens - overlap_tokens
    chunks: list[tuple[str, int, int]] = []

    for start in range(0, len(tokens), step):
        end = min(start + chunk_tokens, len(tokens))
        chunk_text = _ENCODER.decode(tokens[start:end])

        # Get char offsets within original text. Approximate: re-decode prefix
        # to find where the chunk starts.
        prefix_text = _ENCODER.decode(tokens[:start]) if start > 0 else ""
        char_start = len(prefix_text)
        char_end = char_start + len(chunk_text)

        chunks.append((chunk_text.strip(), char_start, char_end))

        if end == len(tokens):
            break

    return chunks
