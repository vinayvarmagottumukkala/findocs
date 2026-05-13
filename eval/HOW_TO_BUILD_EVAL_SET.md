# How to build your eval set

**This is the single most important part of the project.** Without a good eval set, you have no way to claim your ablations show anything. Most junior RAG projects skip this; doing it right is what makes yours stand out.

## Target: 100 Q&A pairs across four categories

| Category | Count | Example |
|----------|-------|---------|
| Factual lookup | 40 | "What was Apple's gross margin in FY2024?" |
| Year-over-year | 25 | "How did Microsoft's R&D spend evolve 2022-2024?" |
| Cross-company | 25 | "Compare Google and Meta's AI capex plans in 2024" |
| Synthesis | 10 | "Which companies disclosed China-Taiwan risks in 2024?" |

## Approach (saves time without sacrificing quality)

### Phase 1: 25 by hand (Day 8, ~3 hours)

Open a 10-K for one company in your indexed set. Pick a section you understand (Item 7 MD&A is most readable). Read a few pages and write 5 questions that the section answers, with the exact answer and citation. Repeat for 5 different companies.

This is slow but it builds your intuition for what makes a good question. Use this intuition to filter the next phase.

### Phase 2: 75 with Claude-assisted generation (Days 9-10, ~5 hours)

Use this prompt with Claude in claude.ai, the API, or your IDE:

```
You are helping me build an evaluation set for a RAG system over SEC 10-K filings.

I will give you a section from a 10-K filing. Generate 5 question-answer pairs where:
- The answer is contained in the passage
- The question is something a financial analyst might realistically ask
- The answer is concise (1-3 sentences) and includes specific numbers/dates where available
- Vary the question difficulty: 2 easy (direct factual lookup), 2 medium (requires synthesis within the passage), 1 hard (requires inference from multiple parts of the passage)

For each pair, return JSON:
{"question": "...", "expected_answer": "...", "category": "factual|yoy_comparison|cross_company|synthesis", "difficulty": "easy|medium|hard"}

PASSAGE:
<paste 10-K section text here>
```

**Critical: human-verify every generated pair.** Claude will hallucinate answers ~10% of the time, often plausibly. Open the actual filing and verify each answer.

For YoY and cross-company questions, you'll need to manually construct them since they span multiple filings. Use Claude to *draft* but always verify against the source documents.

### Phase 3: Annotate citations (Day 10, ~2 hours)

For each Q&A, identify the specific section(s) and filing(s) that contain the answer. The citation format is `TICKER-FY-Item N`. Examples:
- `AAPL-2024-Item 7` — Apple's FY2024 MD&A
- `MSFT-2023-Item 1A` — Microsoft's FY2023 Risk Factors

For YoY questions, list all years' citations. For cross-company, list all companies' citations.

## Quality checks before finalizing

Before declaring your eval set "done", run these sanity checks:

1. **Each category has the target count.** Don't ship with 80 factuals and 20 of everything else.
2. **Difficulty distribution is balanced.** Aim for roughly 40% easy / 40% medium / 20% hard.
3. **Every expected_citation actually maps to a chunk in your indexed collection.** Run a script that checks this. If a citation doesn't appear, your retrieval can never get full credit for that question.
4. **No two questions have the same expected answer.** Variety matters.
5. **Spot-check 10 random questions yourself** by opening the source filing — does the answer match the source? If you find 2+ errors out of 10, your set has a quality problem; do another pass.

## Format

One JSON object per line in `eval/qa_set.jsonl`:

```json
{"question": "...", "expected_answer": "...", "expected_citations": ["TICKER-FY-Item N", ...], "category": "...", "difficulty": "..."}
```

See `qa_set.example.jsonl` for working examples.

## What this gives you for the blog post

Once your eval set is solid, you can write things like:
> "On the 40 factual lookup questions, section-aware chunking achieved Recall@5 of 0.82 vs. 0.71 for fixed-size — an 11pp improvement, primarily on questions about specific dollar figures in financial statements."

That kind of specificity is what hiring managers remember.
