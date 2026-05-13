# Day 7 smoke test notebook

Open `01_smoke_test.ipynb` in Jupyter or VS Code at the end of Week 1.

Run cells in order. Each cell verifies one part of the pipeline.

```python
# Cell 1 — Imports and config
import logging
logging.basicConfig(level=logging.INFO)

from findocs.config import get_settings
settings = get_settings()
print(f"Embedding model: {settings.embedding_model}")
print(f"Generation model: {settings.generation_model}")
print(f"Data dir: {settings.data_dir.absolute()}")
```

```python
# Cell 2 — Check downloaded filings
import json
from pathlib import Path

index = list(map(json.loads, Path("data/parsed/index.jsonl").read_text().splitlines()))
print(f"{len(index)} filings parsed")
print(f"Unique tickers: {len({e['ticker'] for e in index})}")
print(f"Unique fiscal years: {sorted({e['fiscal_year'] for e in index})}")
```

```python
# Cell 3 — Spot check parsing on one filing
sample = index[0]
print(f"Sample: {sample['ticker']} FY{sample['fiscal_year']}")
print(f"Sections: {sample['n_sections']}, chars: {sample['n_chars']:,}")

text = Path(sample["path"]).read_text()
print(text[:2000])
```

```python
# Cell 4 — Test retrieval
from findocs.retrieve import Retriever

retriever = Retriever(collection_name="findocs_fixed", use_reranker=False)
chunks = retriever.retrieve("What was Apple's revenue in 2024?", top_k=5)
for c in chunks:
    print(f"[{c.citation_id()}] score={c.score:.3f}")
    print(f"  {c.text[:200]}...")
    print()
```

```python
# Cell 5 — Test end-to-end answer generation
from findocs.generate import Answerer

answerer = Answerer()
result = answerer.answer("What was Apple's revenue in 2024?", chunks)
print("ANSWER:")
print(result.answer)
print()
print(f"Citations used: {result.citations_used}")
```

If all five cells run without error and the answer is correct + cited, you've passed Week 1. Commit and push.

## Things to check manually

- The answer cites at least one Apple chunk (it should, given the question)
- The cited dollar figures match the actual 10-K (open it on SEC.gov and verify)
- No chunks from non-Apple filings appear in citations (would suggest retrieval is bad)

## If something is broken

- Empty `chunks`: your Qdrant collection has nothing in it. Re-run `scripts/03_chunk_and_embed.py --strategy fixed --recreate`.
- Citations don't match the answer: prompt issue. Look at `generate/answerer.py` system prompt.
- Wrong company answers: retrieval is broken. Look at the chunks returned in Cell 4 — are they from the right ticker?
