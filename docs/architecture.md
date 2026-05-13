# Architecture

## Overall flow

```
                          ┌──────────────────────┐
                          │   User's browser     │
                          └──────────┬───────────┘
                                     │ HTTPS
                          ┌──────────▼───────────┐
                          │  Vercel (Next.js)    │
                          │  - Query UI          │
                          │  - /api/query proxy  │
                          └──────────┬───────────┘
                                     │ HTTPS (rate-limited)
                          ┌──────────▼───────────┐
                          │  AWS API Gateway     │
                          │  POST /query         │
                          └──────────┬───────────┘
                                     │
                          ┌──────────▼───────────┐
                          │     AWS Lambda       │
                          │   handler.py         │
                          └──┬─────┬─────────┬───┘
                             │     │         │
              ┌──────────────┘     │         └─────────────┐
              │                    │                       │
    ┌─────────▼─────────┐ ┌────────▼────────┐  ┌──────────▼──────────┐
    │ OpenAI Embeddings │ │  Qdrant Cloud   │  │  Anthropic / Cohere │
    │ (query embedding) │ │ (vector search) │  │ (generation/rerank) │
    └───────────────────┘ └─────────────────┘  └─────────────────────┘
```

## Offline indexing pipeline (one-time, runs locally)

```
SEC EDGAR ──> raw HTML ──> parsed markdown ──> chunks ──> embeddings ──> Qdrant
              [scripts/01]  [scripts/02]      [scripts/03 per strategy]
                                                                          │
                                                                          ▼
                                                          findocs_fixed
                                                          findocs_section
                                                          findocs_semantic
                                                          (one collection per strategy)
```

## Request lifecycle

1. User types question in the Next.js UI and hits submit.
2. Next.js calls its own `/api/query` route (proxies to Lambda).
3. Lambda receives the request:
   - Embeds the question via OpenAI (~200ms)
   - Queries the appropriate Qdrant collection (~50ms)
   - If reranker is on: calls Cohere rerank (~200ms)
   - Calls Anthropic with the retrieved chunks (~1500ms)
   - Parses citations from the answer
4. Response returns to UI with answer + cited chunks.
5. UI renders answer with clickable citation pills.

Total latency: ~2 seconds typical, ~5 seconds for reranked queries with longer answers.

## Why this architecture

- **Lambda over EC2/Fargate:** zero idle cost; demo can sit unused without burning money.
- **Qdrant Cloud over self-hosted:** no infra to manage; free tier is plenty.
- **Embedding + LLM via API rather than self-hosted:** model quality and cost-per-call are better than what I can host on a free tier.
- **Vercel proxy over direct Lambda:** keeps Lambda URL out of client code; lets me add Vercel-edge rate limiting cheaply.
