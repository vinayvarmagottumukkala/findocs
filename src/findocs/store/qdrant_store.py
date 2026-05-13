"""Thin Qdrant wrapper for indexing and retrieval.

We create one collection per chunking strategy so we can compare them
in the ablation without re-indexing.
"""

from __future__ import annotations

import logging
import uuid

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from findocs.chunking import Chunk
from findocs.config import get_settings

logger = logging.getLogger(__name__)


class QdrantStore:
    """Manages one Qdrant collection for a given chunking strategy."""

    def __init__(self, collection_name: str):
        settings = get_settings()
        self.collection_name = collection_name
        self.dim = settings.embedding_dim
        self.client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)

    def ensure_collection(self, recreate: bool = False) -> None:
        """Create the collection if it doesn't exist."""
        exists = self.client.collection_exists(self.collection_name)
        if exists and recreate:
            logger.info(f"Deleting existing collection {self.collection_name}")
            self.client.delete_collection(self.collection_name)
            exists = False
        if not exists:
            logger.info(f"Creating collection {self.collection_name} (dim={self.dim})")
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=self.dim, distance=Distance.COSINE),
            )

    def upsert(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        """Upsert chunks with their embeddings."""
        if len(chunks) != len(vectors):
            raise ValueError("chunks and vectors must be same length")

        points = [
            PointStruct(
                id=self._stable_uuid(chunk.id),
                vector=vec,
                payload={
                    "ticker": chunk.ticker,
                    "fiscal_year": chunk.fiscal_year,
                    "section": chunk.section,
                    "chunk_index": chunk.chunk_index,
                    "char_start": chunk.char_start,
                    "char_end": chunk.char_end,
                    "text": chunk.text,
                    **chunk.extra,
                },
            )
            for chunk, vec in zip(chunks, vectors, strict=True)
        ]

        # Batch upserts to avoid request-size limits
        batch_size = 100
        for i in range(0, len(points), batch_size):
            self.client.upsert(collection_name=self.collection_name, points=points[i : i + batch_size])

    def search(
        self,
        query_vector: list[float],
        top_k: int = 10,
        filters: dict | None = None,  # noqa: ARG002 (future use)
    ) -> list[dict]:
        """Return top-k chunks for a query embedding."""
        hits = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
        ).points
        return [
            {"score": hit.score, "id": str(hit.id), **(hit.payload or {})}
            for hit in hits
        ]

    @staticmethod
    def _stable_uuid(key: str) -> str:
        """Convert a string id into a deterministic UUID5 (Qdrant requires UUID or int)."""
        return str(uuid.uuid5(uuid.NAMESPACE_OID, key))
