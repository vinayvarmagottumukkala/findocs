"""Parse downloaded 10-K HTML files into structured markdown.

Usage:
    python scripts/02_parse_filings.py

Reads from: data/raw/sec-edgar-filings/<TICKER>/10-K/<accession>/primary-document.html
Writes to:  data/parsed/<TICKER>__<fiscal_year>.md
            data/parsed/index.jsonl  (one line per parsed filing with metadata)
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from rich.console import Console
from rich.progress import track

from findocs.config import get_settings
from findocs.data.parse import parse_filing

console = Console()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    settings = get_settings()

    raw_root = settings.raw_dir / "sec-edgar-filings"
    if not raw_root.exists():
        console.print(f"[red]No filings found at {raw_root}. Run scripts/01_download_filings.py first.")
        return

    settings.parsed_dir.mkdir(parents=True, exist_ok=True)
    index_path = settings.parsed_dir / "index.jsonl"

    filing_paths: list[tuple[str, Path]] = []
    for ticker_dir in raw_root.iterdir():
        if not ticker_dir.is_dir():
            continue
        ticker = ticker_dir.name
        for filing_dir in (ticker_dir / "10-K").glob("*/"):
            primary = filing_dir / "primary-document.html"
            if primary.exists():
                filing_paths.append((ticker, primary))

    console.print(f"Found {len(filing_paths)} filings to parse")

    parsed_count = 0
    with open(index_path, "w") as index_file:
        for ticker, path in track(filing_paths, description="Parsing"):
            result = parse_filing(path, ticker)
            if not result:
                continue
            out_name = f"{result.ticker}__{result.fiscal_year}.md"
            out_path = settings.parsed_dir / out_name
            out_path.write_text(result.to_markdown(), encoding="utf-8")

            # Skip filings where parsing went badly wrong (too few sections)
            if len(result.sections) < 3:
                console.print(f"  [yellow]Suspicious: {out_name} only has {len(result.sections)} sections")

            index_file.write(
                json.dumps(
                    {
                        "ticker": result.ticker,
                        "fiscal_year": result.fiscal_year,
                        "accession": result.accession_number,
                        "n_sections": len(result.sections),
                        "n_chars": sum(len(v) for v in result.sections.values()),
                        "path": str(out_path),
                    }
                )
                + "\n"
            )
            parsed_count += 1

    console.print(f"\n[green]Parsed {parsed_count} filings -> {settings.parsed_dir}")


if __name__ == "__main__":
    main()
