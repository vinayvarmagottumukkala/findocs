"""Retrieval combining dense vector search with optional reranking.

For the ablation, you'll toggle:
  - reranker on/off (Cohere rerank-3)
  - top_k (5/10/20)
  - dense-only vs hybrid (dense + BM25; you implement BM25 in Week 2)
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

import cohere

from findocs.config import get_settings
from findocs.embed import OpenAIEmbedder
from findocs.store import QdrantStore

logger = logging.getLogger(__name__)


@dataclass
class RetrievedChunk:
    """A single retrieved chunk with score and metadata."""

    text: str
    ticker: str
    fiscal_year: int
    section: str
    score: float
    rerank_score: float | None = None

    def citation_id(self) -> str:
        """Short citation tag, e.g. 'AAPL-2024-Item 1A'."""
        return f"{self.ticker}-{self.fiscal_year}-{self.section.split('-')[0].strip()}"


class Retriever:
    """Top-level retrieval pipeline."""

    def __init__(
        self,
        collection_name: str,
        embedder: OpenAIEmbedder | None = None,
        use_reranker: bool = False,
        rerank_top_n: int = 5,
    ):
        self.store = QdrantStore(collection_name)
        self.embedder = embedder or OpenAIEmbedder()
        self.use_reranker = use_reranker
        self.rerank_top_n = rerank_top_n

        settings = get_settings()
        self.cohere_client = (
            cohere.ClientV2(api_key=settings.cohere_api_key) if use_reranker else None
        )
        self.reranker_model = settings.reranker_model

    def retrieve(self, query: str, top_k: int = 10) -> list[RetrievedChunk]:
        """Retrieve top-k chunks for a query.

        If `use_reranker`, we fetch `top_k * 3` from the vector store and
        rerank to `rerank_top_n` final results.
        """
        # Step 1: dense retrieval
        query_vec = self.embedder.embed([query])[0]
        fetch_k = top_k * 3 if self.use_reranker else top_k
        hits = self.store.search(query_vec, top_k=fetch_k)

        results = [
            RetrievedChunk(
                text=h["text"],
                ticker=h["ticker"],
                fiscal_year=h["fiscal_year"],
                section=h["section"],
                score=h["score"],
            )
            for h in hits
        ]

        # Step 2: optional rerank
        if self.use_reranker and self.cohere_client and results:
            rerank_resp = self.cohere_client.rerank(
                model=self.reranker_model,
                query=query,
                documents=[r.text for r in results],
                top_n=self.rerank_top_n,
            )
            reranked = []
            for result in rerank_resp.results:
                chunk = results[result.index]
                chunk.rerank_score = result.relevance_score
                reranked.append(chunk)
            results = reranked

        return results[:top_k] if not self.use_reranker else results
