"""Section-aware chunking.

The 10-K is already structured into Items (sections). The parser preserves
this. Section-aware chunking respects these boundaries:

  - One section becomes one chunk if it fits within `max_tokens`.
  - Otherwise, split the section into sub-chunks at paragraph boundaries.
  - Within a section, prefer splits that keep semantically related paragraphs
    together (e.g., don't split a table from its caption).

YOU WILL IMPLEMENT THIS in Week 1, Day 4.

Why we leave this for you: implementation choices here (paragraph boundary
detection, table handling, header preservation in each sub-chunk) are exactly
the kind of decisions a hiring manager will ask about. Make the calls
yourself and document them in docs/decisions.md.

Starter sketch below — replace the NotImplementedError with your code.
"""

from __future__ import annotations

import tiktoken

from findocs.chunking.types import Chunk
from findocs.data.parse import ParsedFiling

_ENCODER = tiktoken.get_encoding("cl100k_base")

DEFAULT_MAX_TOKENS = 512
DEFAULT_MIN_TOKENS = 50  # don't create chunks smaller than this


def chunk_section_aware(
    filing: ParsedFiling,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    min_tokens: int = DEFAULT_MIN_TOKENS,
) -> list[Chunk]:
    """Section-aware chunking.

    Algorithm sketch:
      1. For each section in filing.sections:
         a. If token count <= max_tokens, emit one chunk (the whole section).
         b. Else, split section into paragraphs (`text.split("\\n\\n")`).
         c. Greedily pack paragraphs into chunks of up to max_tokens.
         d. Merge any final chunk smaller than min_tokens into the previous one.
      2. Set chunk.extra["strategy"] = "section".

    Hints:
      - Use `_ENCODER.encode(text)` to count tokens.
      - Track char_start/char_end relative to the section text so citation
        offsets stay correct.
      - Consider including the section name as a header prefix in each
        chunk's text so the embedding picks up section context. Document
        this decision.
    """
    raise NotImplementedError(
        "Implement section-aware chunking. See docstring for algorithm sketch."
    )
