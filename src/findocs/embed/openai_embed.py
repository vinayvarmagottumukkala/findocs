"""OpenAI embedding client with batching, retry, and on-disk cache."""

from __future__ import annotations

import hashlib
import logging
import pickle
from pathlib import Path

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential
from tqdm import tqdm

from findocs.config import get_settings

logger = logging.getLogger(__name__)


class OpenAIEmbedder:
    """Batched OpenAI embedding client with disk cache.

    The disk cache is important: re-running indexing during development
    should not re-pay for embeddings. We key on (model, text-hash).
    """

    def __init__(self, model: str | None = None, cache_dir: Path | None = None):
        settings = get_settings()
        self.model = model or settings.embedding_model
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.cache_dir = cache_dir or (settings.cache_dir / "embeddings")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.dim = settings.embedding_dim

    def embed(self, texts: list[str], batch_size: int = 100) -> list[list[float]]:
        """Embed a list of texts. Hits cache where possible."""
        cached: dict[int, list[float]] = {}
        to_fetch: list[tuple[int, str]] = []

        for i, text in enumerate(texts):
            cache_key = self._cache_key(text)
            cache_path = self.cache_dir / f"{cache_key}.pkl"
            if cache_path.exists():
                with open(cache_path, "rb") as f:
                    cached[i] = pickle.load(f)
            else:
                to_fetch.append((i, text))

        if to_fetch:
            logger.info(f"Embedding {len(to_fetch)} new texts ({len(cached)} from cache)")
            for batch_start in tqdm(range(0, len(to_fetch), batch_size), desc="Embedding"):
                batch = to_fetch[batch_start : batch_start + batch_size]
                batch_texts = [t for _, t in batch]
                vectors = self._embed_batch(batch_texts)
                for (idx, text), vec in zip(batch, vectors, strict=True):
                    cached[idx] = vec
                    cache_path = self.cache_dir / f"{self._cache_key(text)}.pkl"
                    with open(cache_path, "wb") as f:
                        pickle.dump(vec, f)

        return [cached[i] for i in range(len(texts))]

    @retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=2, max=30))
    def _embed_batch(self, texts: list[str]) -> list[list[float]]:
        response = self.client.embeddings.create(input=texts, model=self.model)
        return [item.embedding for item in response.data]

    def _cache_key(self, text: str) -> str:
        h = hashlib.sha256(f"{self.model}|{text}".encode()).hexdigest()
        return h[:32]
