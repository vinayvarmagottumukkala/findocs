# Design decisions

Document your choices here as you make them. This is what hiring managers will quiz you on in interviews. Each decision should answer: *what alternatives did you consider, what did you choose, and why?*

## Chunking strategy

**Decision:** Implement all three (fixed, section-aware, semantic) and compare in ablation.

**Alternatives considered:**
- Just fixed-size: simpler but probably worse on retrieval. Doesn't tell a story.
- Just semantic: hot in 2024 but expensive and probably overkill for structured documents.

**Rationale:** 10-Ks have meaningful structure (Item sections). A comparison shows whether respecting that structure helps, which is the more interesting research question.

(Update with your actual findings after Week 2.)

## Embedding model

**Decision:** OpenAI `text-embedding-3-small` (1536-dim).

**Alternatives considered:**
- `text-embedding-3-large` (3072-dim): better quality but 2x cost and 2x storage.
- BAAI/bge-small-en-v1.5 (open-source, self-hosted): free but operational overhead.
- voyage-finance-2 (domain-tuned): potentially better for finance but currently in beta.

**Rationale:** `text-embedding-3-small` is the standard cheap baseline. For an ablation project, starting with the simplest reasonable choice and showing what reranking adds is more interesting than tweaking embedding models.

## Vector store

**Decision:** Qdrant Cloud (free tier).

**Alternatives considered:**
- Pinecone: equivalent quality, similar free tier.
- pgvector on RDS: good for production but slower setup.
- FAISS in-process: no infra but doesn't work in serverless cleanly.

**Rationale:** Qdrant's free tier is generous, the API is clean, and the local Docker option means I can develop offline.

## LLM for generation

**Decision:** Claude Sonnet 4.5 via Anthropic API.

**Alternatives considered:**
- GPT-4o: comparable quality, similar price.
- GPT-4o-mini: cheaper but weaker on long-context multi-document synthesis.
- Open-source (Llama 3 70B via Together): cheaper but operationally harder.

**Rationale:** Claude's long-context handling is strong for 10-K passages, and there's stylistic value in showing experience with Anthropic's API given Anthropic is a relevant employer.

## Eval set construction

**Decision:** 100 questions, hand-curated and human-verified, with citation ground truth.

**Alternatives considered:**
- Use an existing benchmark like FinanceBench: would save time but doesn't show I can build evals.
- Auto-generated questions only: faster but quality is too unreliable.

**Rationale:** Eval set quality determines whether ablation results are believable. Building this by hand is the work that gives the project credibility.

## Citation format

**Decision:** `TICKER-FY-Item` (e.g., `AAPL-2024-Item 7`).

**Alternatives considered:**
- Full URLs to SEC.gov + page numbers: most precise but verbose.
- Just ticker + year: not precise enough — which section?

**Rationale:** Compact enough for inline display, precise enough to verify, and maps cleanly to a section in my parsed data.

## What I would do differently

(Write this at the end of the project. Include 2-3 things. Examples of the kind of honest reflection that reads as senior:)

- *"I started chunking before I had a good test set, so my Week 1 baseline numbers were measured against a 12-question set that turned out to be biased toward factual lookup. When I built the proper 100-question set in Week 2, the relative performance of strategies shifted."*
- *"I underestimated how much 10-K formatting varies across companies. My parser handles 80% of filings cleanly but breaks on ~20%, which biases my eval set toward the companies my parser handles well."*
- *"I didn't implement metadata filtering at retrieval time. For cross-company questions, I rely on the retriever to pull from multiple companies, but it sometimes returns 8 chunks from the same filing. Adding a per-ticker diversity constraint would help."*
