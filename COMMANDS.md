# Command reference

Every command you'll run during this project, in order.

## One-time setup

```bash
# Create venv and install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Copy env template and fill in values
cp .env.example .env
# (then edit .env)

# Verify setup
pytest tests/test_smoke.py -v
```

## Week 1

```bash
# Day 1-2: Download 10-K filings
python scripts/01_download_filings.py
# Expected runtime: 10-20 minutes
# Expected output: ~150 filings in data/raw/

# Day 3: Parse filings
python scripts/02_parse_filings.py
# Expected output: ~150 markdown files in data/parsed/

# Day 5: Chunk and embed (fixed strategy first — the others need your implementation)
python scripts/03_chunk_and_embed.py --strategy fixed --recreate
# Expected output: 'Upserted N chunks into Qdrant collection findocs_fixed'
# Expected runtime: 10-15 minutes (mostly embedding API calls)
# Expected cost: ~$2 in OpenAI embedding tokens

# Day 5: After implementing section and semantic chunkers
python scripts/03_chunk_and_embed.py --strategy section --recreate
python scripts/03_chunk_and_embed.py --strategy semantic --recreate

# Day 6: Test queries
python scripts/04_query.py "What was Apple's revenue in 2024?"
python scripts/04_query.py --strategy section --rerank "Compare Microsoft and Google AI capex"
```

## Week 2

```bash
# Day 11+: Run baseline evals (assumes you have eval/qa_set.jsonl)
python scripts/05_run_eval.py --strategy fixed --top-k 10
python scripts/05_run_eval.py --strategy section --top-k 10
python scripts/05_run_eval.py --strategy semantic --top-k 10

# Day 12: Reranker ablation
python scripts/05_run_eval.py --strategy fixed --top-k 10 --rerank
python scripts/05_run_eval.py --strategy section --top-k 10 --rerank
python scripts/05_run_eval.py --strategy semantic --top-k 10 --rerank

# Day 12: Top-k ablation
python scripts/05_run_eval.py --strategy section --top-k 5
python scripts/05_run_eval.py --strategy section --top-k 20

# Day 13: Hybrid retrieval (you'll add a --hybrid flag to retriever)
python scripts/05_run_eval.py --strategy section --top-k 10 --hybrid

# Optional: generate answers and measure faithfulness/citation accuracy
python scripts/05_run_eval.py --strategy section --top-k 10 --rerank --generate-answers
# Expected cost: ~$5 in Claude API tokens for 100 questions
```

## Week 3

```bash
# Day 15-16: Set up frontend
cd frontend
npx create-next-app@latest . --typescript --tailwind --app --no-src-dir --import-alias "@/*"
npm install lucide-react
npm run dev  # local dev server

# Day 17: Build and deploy Lambda container
cd ../lambda
docker build -t findocs-lambda .

# Create ECR repo (one-time)
aws ecr create-repository --repository-name findocs-lambda --region ap-southeast-2

# Tag and push
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
docker tag findocs-lambda:latest $ACCOUNT.dkr.ecr.ap-southeast-2.amazonaws.com/findocs-lambda:latest
aws ecr get-login-password --region ap-southeast-2 | \
  docker login --username AWS --password-stdin $ACCOUNT.dkr.ecr.ap-southeast-2.amazonaws.com
docker push $ACCOUNT.dkr.ecr.ap-southeast-2.amazonaws.com/findocs-lambda:latest

# Then create Lambda + API Gateway through the AWS Console
# (more reliable than CLI for first-time setup)

# Day 18: Deploy frontend
cd ../frontend
vercel
# Add AWS_API_URL to Vercel dashboard env vars
vercel --prod

# Day 20: Verify the live demo works end-to-end
curl https://YOUR-DEMO.vercel.app/api/query \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"question": "What was Apple revenue in 2024?", "strategy": "section", "rerank": true, "top_k": 8}'
```

## Useful while developing

```bash
# Inspect Qdrant collections
python -c "from qdrant_client import QdrantClient; from findocs.config import get_settings; s = get_settings(); c = QdrantClient(url=s.qdrant_url, api_key=s.qdrant_api_key); print(c.get_collections())"

# Count points in a collection
python -c "from findocs.store import QdrantStore; print(QdrantStore('findocs_fixed').client.count('findocs_fixed').count)"

# Aggregate eval results across runs
python -c "import pandas as pd; from pathlib import Path; df = pd.concat([pd.read_csv(p) for p in Path('eval/results').glob('*.csv')]); print(df.groupby('config')[['recall_at_5','recall_at_10','mrr']].mean())"

# Lint and format
ruff check src/ scripts/ tests/
ruff format src/ scripts/ tests/
```

## Cost monitoring

```bash
# OpenAI usage: https://platform.openai.com/usage
# Anthropic usage: https://console.anthropic.com/settings/usage
# AWS billing: https://console.aws.amazon.com/billing/home

# Set billing alerts on all three platforms before you start.
# A reasonable cap is US$30 OpenAI, US$30 Anthropic, US$10 AWS.
```
