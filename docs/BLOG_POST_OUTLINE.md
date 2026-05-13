# Blog post outline

Target: 800-1000 words. Hiring managers won't read longer.

## Working title options

- "What I learned building a production RAG system over 150 SEC filings"
- "How chunking strategy shaped RAG quality on financial documents"
- "Building FinDocs AI: lessons from an end-to-end 10-K Q&A system"

## Structure

### 1. Hook (100 words)

Lead with the *problem*, not the technology. Something like:

> Analyst teams at hedge funds and asset managers spend hours each week digging through SEC 10-K filings to answer questions like "How has Microsoft's R&D allocation shifted since the AI investment ramp?" or "Which semiconductor companies are most exposed to Taiwan supply chains?" Building a system that answers these accurately, with citations, isn't just demo-worthy — it's a problem firms like BlackRock and Bridgewater are actively trying to solve. So I built one over 8 weeks to see what's actually hard about it.

### 2. The system at a glance (150 words)

Architecture diagram + a few sentences on what each piece does. Drop one or two notable design decisions inline — readers will be looking for signal that you made real choices.

### 3. The thing that mattered most: the eval set (200 words)

This is the section that separates your post from the 10,000 other "I built a RAG" posts. Explain:
- Why a 100-question eval set matters
- How you structured the four categories (factual / yoy / cross-company / synthesis)
- The Claude-assisted, human-verified workflow
- One concrete example of a question Claude generated that you had to throw out and why

This section is what hiring managers actually screenshot to share.

### 4. Findings — the ablation table (250 words)

A real table. Numbers, not vibes. Example:

| Configuration | Recall@5 | Recall@10 | MRR | Faithfulness |
|---|---|---|---|---|
| Fixed chunks, no rerank | 0.61 | 0.78 | 0.52 | 0.86 |
| Section chunks, no rerank | 0.73 | 0.85 | 0.64 | 0.89 |
| Semantic chunks, no rerank | 0.71 | 0.84 | 0.62 | 0.88 |
| Fixed chunks + Cohere rerank | 0.79 | — | 0.71 | 0.91 |
| Section chunks + Cohere rerank | **0.84** | — | **0.76** | **0.93** |

Then 2-3 paragraphs on what's interesting:
- "Section-aware chunking beats fixed-size by 12pp on Recall@5, mostly on questions targeting specific Items (1A Risk Factors, 7 MD&A) where the structural information helps the embedding."
- "Reranking adds 6-8pp uniformly across chunking strategies — it's the highest-value single addition. Semantic chunking and section-aware end up close after reranking, suggesting the reranker compensates for chunking suboptimality."
- "Faithfulness stays high across all configs (>0.85). The harder failure mode is *no answer when there should be one* — happens on 14% of cross-company synthesis questions because the retriever rarely pulls chunks from 3+ filings simultaneously."

### 5. What I got wrong (150 words)

This is the senior-coded paragraph. Two examples of intellectual honesty:

> I underestimated how much 10-K formatting varies. My parser handles 80% of filings cleanly but trips on ~20% — usually older Apple and Berkshire filings with non-standard HTML structure. This biases my eval set toward the companies my parser handles well, which I should have flagged earlier.

> I didn't add per-document diversity constraints to retrieval. For cross-company questions, the retriever sometimes returns 7-of-8 chunks from a single filing, even when the question explicitly asks about multiple companies. Adding a max-per-ticker filter would likely fix half the cross-company failure cases.

### 6. Try it / read the code (50 words)

Live demo link. GitHub link. Optionally: "Hiring managers — happy to walk through this. [email]."

## Tone notes

- Use first-person but don't make it about you. Make it about the problem and what you found.
- Resist the urge to explain RAG from scratch. Assume the reader knows.
- One specific number per paragraph, minimum. Vagueness kills.
- No emojis. No "thread" formatting. Treat it as a magazine article.

## Distribution

Once published:
- Post the link on LinkedIn with a 2-paragraph teaser
- Submit to Hacker News on a Monday or Tuesday morning (US time) with title "Show HN: I built a RAG system over 150 SEC 10-K filings"
- Cross-post to your portfolio site
- Send the link to 10 hiring managers via cold email
