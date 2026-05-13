"""Shared types for chunking."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Chunk:
    """A single chunk of a filing, ready for embedding."""

    text: str
    ticker: str
    fiscal_year: int
    section: str
    chunk_index: int  # position within the filing
    char_start: int  # offset in the parent section
    char_end: int
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def id(self) -> str:
        """Stable id usable as a Qdrant point id."""
        return f"{self.ticker}__{self.fiscal_year}__{self.section}__{self.chunk_index}".replace(
            " ", "_"
        ).replace("&", "and")
