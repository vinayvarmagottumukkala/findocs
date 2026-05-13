"""AWS Lambda handler for the /query endpoint.

POST /query
Body: {
    "question": "...",
    "strategy": "fixed" | "section" | "semantic",
    "rerank": true|false,
    "top_k": 8
}

Response: {
    "question": "...",
    "answer": "...",
    "citations": [
        {"tag": "AAPL-2024-Item 7", "score": 0.84, "rerank_score": 0.92, "text": "..."},
        ...
    ]
}
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any

from findocs.generate import Answerer
from findocs.retrieve import Retriever

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Reuse retriever instances across warm invocations (per Lambda container)
_RETRIEVERS: dict[tuple[str, bool], Retriever] = {}
_ANSWERER: Answerer | None = None

ALLOWED_ORIGIN = os.environ.get("ALLOWED_ORIGIN", "*")


def lambda_handler(event: dict, context: Any) -> dict:  # noqa: ARG001
    """Lambda entry point for HTTP API requests."""
    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return _response(400, {"error": "Invalid JSON body"})

    question = (body.get("question") or "").strip()
    if not question:
        return _response(400, {"error": "Missing 'question'"})
    if len(question) > 500:
        return _response(400, {"error": "Question must be under 500 characters"})

    strategy = body.get("strategy", "fixed")
    if strategy not in ("fixed", "section", "semantic"):
        return _response(400, {"error": "strategy must be one of: fixed, section, semantic"})

    rerank = bool(body.get("rerank", False))
    top_k = int(body.get("top_k", 8))
    top_k = max(1, min(top_k, 20))  # clamp

    try:
        retriever = _get_retriever(strategy, rerank, top_k)
        chunks = retriever.retrieve(question, top_k=top_k)

        answerer = _get_answerer()
        result = answerer.answer(question, chunks)

        return _response(
            200,
            {
                "question": question,
                "answer": result.answer,
                "citations_used": result.citations_used,
                "chunks": [
                    {
                        "tag": c.citation_id(),
                        "ticker": c.ticker,
                        "fiscal_year": c.fiscal_year,
                        "section": c.section,
                        "score": c.score,
                        "rerank_score": c.rerank_score,
                        "text": c.text[:500] + ("..." if len(c.text) > 500 else ""),
                    }
                    for c in chunks
                ],
            },
        )
    except Exception as exc:
        logger.exception("Query failed")
        return _response(500, {"error": str(exc)})


def _get_retriever(strategy: str, rerank: bool, top_k: int) -> Retriever:
    key = (strategy, rerank)
    if key not in _RETRIEVERS:
        _RETRIEVERS[key] = Retriever(
            collection_name=f"findocs_{strategy}",
            use_reranker=rerank,
            rerank_top_n=top_k,
        )
    return _RETRIEVERS[key]


def _get_answerer() -> Answerer:
    global _ANSWERER
    if _ANSWERER is None:
        _ANSWERER = Answerer()
    return _ANSWERER


def _response(status: int, body: dict) -> dict:
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": ALLOWED_ORIGIN,
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type",
        },
        "body": json.dumps(body),
    }
