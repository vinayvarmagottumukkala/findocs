"""Semantic chunking using embedding similarity.

Idea: split on natural semantic break points by comparing consecutive
sentence embeddings. Where similarity drops below a threshold, start a new
chunk.

YOU WILL IMPLEMENT THIS in Week 1, Day 4.

The straightforward approach uses LangChain's `SemanticChunker` from
`langchain_text_splitters`. If you want to do it yourself (better learning,
better story for interviews):

  1. Split text into sentences (use `nltk.sent_tokenize` or a regex).
  2. Embed each sentence with OpenAI's embedding model.
  3. Compute cosine similarity between consecutive sentence pairs.
  4. Find indices where similarity drops below the 95th percentile of all
     gaps (this is the "breakpoint percentile" heuristic from the original
     paper).
  5. Group sentences between breakpoints into chunks.
  6. Cap each chunk at `max_tokens` and split if exceeded.

Cost note: this chunking strategy requires embedding every sentence
*before* deciding chunk boundaries. For 150 filings of ~80k tokens each,
this is roughly 12M tokens through the embedding API — about $0.24 at
text-embedding-3-small pricing. Manageable.

Document your similarity threshold choice and its effect in
docs/decisions.md. The threshold is a major variable in the ablation.
"""

from __future__ import annotations

from findocs.chunking.types import Chunk
from findocs.data.parse import ParsedFiling


def chunk_semantic(
    filing: ParsedFiling,
    breakpoint_percentile: float = 95.0,
    max_tokens: int = 512,
) -> list[Chunk]:
    """Semantic chunking using sentence embedding similarity.

    See module docstring for algorithm. Implement either from scratch or
    by wrapping `langchain_text_splitters.SemanticChunker`.
    """
    raise NotImplementedError(
        "Implement semantic chunking. See docstring for algorithm sketch."
    )
