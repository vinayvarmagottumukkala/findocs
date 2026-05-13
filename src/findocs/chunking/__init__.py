"""Chunking strategies for 10-K filings.

We implement three strategies to compare in ablation:
  - fixed: simple fixed-size with overlap
  - section: split on 10-K section boundaries, then size-cap
  - semantic: use embedding similarity to find natural break points
"""

from findocs.chunking.fixed import chunk_fixed
from findocs.chunking.section import chunk_section_aware
from findocs.chunking.semantic import chunk_semantic
from findocs.chunking.types import Chunk

CHUNKERS = {
    "fixed": chunk_fixed,
    "section": chunk_section_aware,
    "semantic": chunk_semantic,
}

__all__ = ["Chunk", "CHUNKERS", "chunk_fixed", "chunk_section_aware", "chunk_semantic"]
