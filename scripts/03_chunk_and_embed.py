"""Chunk parsed filings, embed, and upsert to Qdrant.

Usage:
    python scripts/03_chunk_and_embed.py --strategy fixed
    python scripts/03_chunk_and_embed.py --strategy section
    python scripts/03_chunk_and_embed.py --strategy semantic

Run this once per strategy. Each strategy gets its own Qdrant collection
(findocs_fixed, findocs_section, findocs_semantic) so you can compare them
side-by-side in the ablation.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import click
from rich.console import Console
from rich.progress import track

from findocs.chunking import CHUNKERS, Chunk
from findocs.config import get_settings
from findocs.data.parse import ParsedFiling
from findocs.embed import OpenAIEmbedder
from findocs.store import QdrantStore

console = Console()


def _load_filing(path: Path, ticker: str, fiscal_year: int) -> ParsedFiling:
    """Reverse the markdown serialization to get back a ParsedFiling."""
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")

    sections: dict[str, str] = {}
    current_section: str | None = None
    buffer: list[str] = []
    for line in lines:
        if line.startswith("## "):
            if current_section is not None:
                sections[current_section] = "\n".join(buffer).strip()
            current_section = line[3:].strip()
            buffer = []
        elif line.startswith("# "):
            continue  # title line
        else:
            buffer.append(line)
    if current_section is not None:
        sections[current_section] = "\n".join(buffer).strip()

    return ParsedFiling(
        ticker=ticker,
        fiscal_year=fiscal_year,
        accession_number="",
        sections=sections,
        raw_text=text,
    )


@click.command()
@click.option(
    "--strategy",
    type=click.Choice(["fixed", "section", "semantic"]),
    required=True,
    help="Chunking strategy",
)
@click.option("--recreate", is_flag=True, help="Drop and recreate the collection")
@click.option("--limit", type=int, default=None, help="Limit number of filings (for testing)")
def main(strategy: str, recreate: bool, limit: int | None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    settings = get_settings()

    index_path = settings.parsed_dir / "index.jsonl"
    if not index_path.exists():
        console.print(f"[red]No parsed filings index at {index_path}. Run scripts/02_parse_filings.py first.")
        return

    filings_index = [json.loads(line) for line in index_path.read_text().splitlines()]
    if limit:
        filings_index = filings_index[:limit]

    console.print(f"Chunking {len(filings_index)} filings with strategy={strategy}")

    chunker = CHUNKERS[strategy]
    all_chunks: list[Chunk] = []
    for entry in track(filings_index, description="Chunking"):
        filing = _load_filing(Path(entry["path"]), entry["ticker"], entry["fiscal_year"])
        try:
            chunks = chunker(filing)
            all_chunks.extend(chunks)
        except NotImplementedError as exc:
            console.print(f"[red]{exc}")
            console.print(f"[red]Strategy '{strategy}' is not yet implemented.")
            return
        except Exception as exc:  # noqa: BLE001
            console.print(f"[yellow]Failed to chunk {filing.ticker} {filing.fiscal_year}: {exc}")

    console.print(f"Produced {len(all_chunks)} chunks total")

    # Embed
    embedder = OpenAIEmbedder()
    texts = [c.text for c in all_chunks]
    vectors = embedder.embed(texts, batch_size=100)

    # Upsert
    collection = f"findocs_{strategy}"
    store = QdrantStore(collection)
    store.ensure_collection(recreate=recreate)
    store.upsert(all_chunks, vectors)

    console.print(f"[green]Upserted {len(all_chunks)} chunks into Qdrant collection '{collection}'")


if __name__ == "__main__":
    main()
