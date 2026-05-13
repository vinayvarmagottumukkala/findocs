# FinDocs AI — Production RAG over SEC 10-K Filings

A multi-document retrieval-augmented Q&A system over SEC 10-K filings, deployed end-to-end on AWS with a Next.js frontend and a rigorous evaluation harness.

> **This is a working starter kit.** The code in `src/` is functional but deliberately stops short of finishing the project — you need to do the chunking ablations, build the eval set, run experiments, and write up findings. That's the work that matters for your portfolio.

## What you're building

```
┌──────────────┐         ┌──────────────┐         ┌─────────────────┐
│  Next.js UI  │ ──HTTP──▶ API Gateway  │ ──────▶  AWS Lambda      │
│  (Vercel)    │         │              │         │                 │
└──────────────┘         └──────────────┘         │  ┌────────────┐ │
                                                  │  │ Retrieve   │─┼──▶  Qdrant
                                                  │  │ Generate   │─┼──▶  Claude
                                                  │  └────────────┘ │
                                                  └─────────────────┘
                                                          │
                                                          ▼
                                                       S3 (raw + parsed filings)
```

## Quick start

1. Read `SETUP.md` for environment and API key setup (~30 min, do this first).
2. Run the data pipeline scripts in order (`scripts/01_*.py` through `scripts/03_*.py`).
3. Try a sample query with `scripts/04_query.py`.
4. Then work through the weekly plan below.

## Three-week execution plan

### Week 1 — Pipeline and baseline retrieval

| Day | Task | What you run / build |
|-----|------|-----------------------|
| 1–2 | Setup + data acquisition | `SETUP.md` → `scripts/01_download_filings.py` |
| 3 | Parse filings | `scripts/02_parse_filings.py` |
| 4 | Implement remaining chunking strategies | Edit `src/findocs/chunking/section.py` and `semantic.py` |
| 5 | Chunk + embed | `scripts/03_chunk_and_embed.py` (run 3×, once per strategy) |
| 6 | Baseline retrieval working end-to-end | `scripts/04_query.py "What was Apple's gross margin in FY2024?"` |
| 7 | Notebook smoke test + commit | `notebooks/01_smoke_test.ipynb` |

**End of Week 1 deliverable:** All three chunking strategies indexed in Qdrant; baseline retrieval returns reasonable answers with citations.

### Week 2 — Evaluation harness

| Day | Task | What you run / build |
|-----|------|-----------------------|
| 8 | Build 25 eval Q&A pairs by hand | Add to `eval/qa_set.jsonl` |
| 9 | Build 75 more (Claude-assisted, human-verified) | See `eval/HOW_TO_BUILD_EVAL_SET.md` |
| 10 | Implement metrics | Edit `src/findocs/eval/metrics.py` |
| 11 | Run baseline evals (one per chunking strategy) | `scripts/05_run_eval.py --config configs/baseline_fixed.yaml` |
| 12 | Run reranker ablation | Edit retrieve module to add Cohere rerank; rerun eval |
| 13 | Run hybrid retrieval ablation | Add BM25 path; rerun |
| 14 | Compile results | `eval/results.csv` |

**End of Week 2 deliverable:** 8+ configurations evaluated with numeric results; rough findings drafted.

### Week 3 — Frontend, deploy, write-up

| Day | Task |
|-----|------|
| 15–16 | Next.js frontend (see `frontend/README.md`) |
| 17 | Lambda packaging and deploy (see `lambda/README.md`) |
| 18 | Vercel deploy of frontend, wire to API Gateway URL |
| 19 | Write blog post (see `docs/BLOG_POST_OUTLINE.md`) |
| 20 | Record 90-second demo video |
| 21 | Final polish: README, repo cleanup, publish blog |

**End of Week 3 deliverable:** Live demo URL, public repo, published blog post, demo video.

## Repository layout

```
findocs-ai/
├── README.md                    ← you are here
├── SETUP.md                     ← environment setup, READ FIRST
├── pyproject.toml               ← dependencies, pinned
├── .env.example                 ← copy to .env and fill in
│
├── src/findocs/                 ← library code
│   ├── config.py                ← settings via env vars
│   ├── data/                    ← SEC EDGAR download + 10-K parsing
│   ├── chunking/                ← fixed / section-aware / semantic
│   ├── embed/                   ← OpenAI embeddings client
│   ├── store/                   ← Qdrant vector store
│   ├── retrieve/                ← retrieval pipeline
│   ├── generate/                ← Claude answer generation with citations
│   └── eval/                    ← metrics + eval runner
│
├── scripts/                     ← thin CLI runners
│   ├── 01_download_filings.py
│   ├── 02_parse_filings.py
│   ├── 03_chunk_and_embed.py
│   ├── 04_query.py
│   └── 05_run_eval.py
│
├── eval/
│   ├── qa_set.example.jsonl     ← format example, build full set here
│   └── HOW_TO_BUILD_EVAL_SET.md
│
├── lambda/                      ← AWS Lambda packaging
├── frontend/                    ← Next.js scaffold instructions
├── tests/                       ← pytest smoke tests
└── docs/                        ← architecture notes, blog outline
```

## Definition of done

- [ ] Public GitHub repo with clean README and reproducible setup
- [ ] Live demo URL working
- [ ] 100-item eval set published in repo
- [ ] At least 8 configurations evaluated with numeric results
- [ ] Blog post published with specific quantitative findings
- [ ] 90-second demo video linked from README
- [ ] Architecture diagram in README

## Budget

Total expected cost across the project: **US$30–60**.
- OpenAI embeddings: ~$5 (one-time indexing)
- Claude API: ~$15–30 (development + eval runs)
- Qdrant Cloud: free tier
- Cohere rerank: free tier (1000 calls/month)
- AWS Lambda + API Gateway: pennies (free tier covers it)
- Vercel: free tier

## What "good" looks like for a hiring manager

When they open your repo, they should see in the first 30 seconds:
1. A working live demo link
2. A specific quantitative finding in the README (e.g., "Reranker improved Recall@5 by 18pp")
3. An architecture diagram
4. A `docs/decisions.md` showing you thought about tradeoffs

When they open the blog post, they should find:
1. The problem framed as a finance-industry problem, not a tech problem
2. A specific table of ablation results
3. One paragraph on what you got wrong or would do differently
