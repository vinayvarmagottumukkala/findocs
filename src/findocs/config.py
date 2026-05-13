"""Centralised configuration loaded from environment variables."""

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All runtime config in one place. Reads from .env automatically."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # API keys
    openai_api_key: str = Field(..., alias="OPENAI_API_KEY")
    anthropic_api_key: str = Field(..., alias="ANTHROPIC_API_KEY")
    cohere_api_key: str = Field("", alias="COHERE_API_KEY")  # optional until reranker ablation

    # Qdrant
    qdrant_url: str = Field(..., alias="QDRANT_URL")
    qdrant_api_key: str = Field(..., alias="QDRANT_API_KEY")

    # AWS
    aws_region: str = Field("ap-southeast-2", alias="AWS_DEFAULT_REGION")
    s3_bucket: str = Field(..., alias="S3_BUCKET")

    # SEC
    sec_user_agent: str = Field(..., alias="SEC_USER_AGENT")

    # Model choices
    embedding_model: str = Field("text-embedding-3-small", alias="EMBEDDING_MODEL")
    generation_model: str = Field("claude-sonnet-4-5", alias="GENERATION_MODEL")
    reranker_model: str = Field("rerank-english-v3.0", alias="RERANKER_MODEL")

    # Local paths (created on first use)
    data_dir: Path = Path("data")
    raw_dir: Path = Path("data/raw")
    parsed_dir: Path = Path("data/parsed")
    cache_dir: Path = Path("data/cache")

    # Embedding dimensions (must match the model)
    @property
    def embedding_dim(self) -> int:
        return {
            "text-embedding-3-small": 1536,
            "text-embedding-3-large": 3072,
        }[self.embedding_model]


def get_settings() -> Settings:
    """Singleton-ish accessor. Cached at import time of the caller."""
    return Settings()  # type: ignore[call-arg]


# The 50 companies we'll index. Edit this list if you want different coverage.
DEFAULT_TICKERS = [
    # Tech
    "AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA", "ADBE", "CRM", "ORCL",
    "INTC", "AMD", "CSCO", "IBM", "NFLX",
    # Financials
    "JPM", "BAC", "WFC", "C", "GS", "MS", "BLK", "AXP", "V", "MA",
    # Healthcare
    "JNJ", "UNH", "PFE", "ABBV", "MRK", "LLY", "TMO", "ABT",
    # Consumer
    "WMT", "PG", "KO", "PEP", "NKE", "MCD", "SBUX", "HD", "COST",
    # Industrial/Energy
    "XOM", "CVX", "BA", "CAT", "GE", "LMT", "RTX", "DE",
]

# Fiscal years to download
DEFAULT_FISCAL_YEARS = [2022, 2023, 2024]
