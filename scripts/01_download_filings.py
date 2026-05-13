"""Download 10-K filings from SEC EDGAR.

Usage:
    python scripts/01_download_filings.py
    python scripts/01_download_filings.py --tickers AAPL,MSFT --years 2023,2024

Expected output: 100-150 filings in data/raw/sec-edgar-filings/<TICKER>/10-K/...
Expected runtime: 10-20 minutes for the default 50 tickers x 3 years.
"""

from __future__ import annotations

import logging

import click

from findocs.config import DEFAULT_FISCAL_YEARS, DEFAULT_TICKERS
from findocs.data.download import download_10ks


@click.command()
@click.option("--tickers", default=None, help="Comma-separated tickers (default: all 50)")
@click.option("--years", default=None, help="Comma-separated fiscal years (default: 2022-2024)")
def main(tickers: str | None, years: str | None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    ticker_list = tickers.split(",") if tickers else DEFAULT_TICKERS
    year_list = [int(y) for y in years.split(",")] if years else DEFAULT_FISCAL_YEARS

    print(f"Downloading 10-Ks for {len(ticker_list)} tickers, years {year_list}")
    results = download_10ks(tickers=ticker_list, fiscal_years=year_list)

    total = sum(len(paths) for paths in results.values())
    print(f"\nDownloaded {total} filings across {len([t for t, p in results.items() if p])} tickers")

    # Print failures explicitly so they're noticed
    failures = [t for t, paths in results.items() if not paths]
    if failures:
        print(f"\nNo filings found for: {', '.join(failures)}")
        print("Consider checking the SEC EDGAR website manually for these.")


if __name__ == "__main__":
    main()
