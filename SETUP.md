# Setup — read this first

Estimated time: 30 minutes if you're efficient.

## 1. Local environment

```bash
# Python 3.11+ recommended
python --version

# Create virtual environment
python -m venv .venv
source .venv/bin/activate    # macOS/Linux
# or: .venv\Scripts\activate  # Windows

# Install dependencies
pip install -e ".[dev]"
```

If you don't have `uv` and want faster installs, install it: `pip install uv` and then `uv pip install -e ".[dev]"`.

## 2. Accounts you'll need

Sign up for these (all have free tiers sufficient for this project):

| Service | Purpose | Sign-up |
|---------|---------|---------|
| OpenAI | Embeddings | https://platform.openai.com — add $10 credit |
| Anthropic | LLM for answer generation | https://console.anthropic.com — add $10 credit |
| Qdrant Cloud | Vector DB | https://cloud.qdrant.io — free tier |
| Cohere | Reranker (for ablation) | https://dashboard.cohere.com — free tier (1000 calls/mo) |
| AWS | Lambda + S3 + API Gateway | https://aws.amazon.com — free tier |
| Vercel | Frontend hosting | https://vercel.com — free hobby tier |

Recommended: use a card with a low credit limit for the paid services, or set strict billing alerts. You should not spend more than US$50 across this whole project.

## 3. Set environment variables

```bash
cp .env.example .env
# Fill in the values
```

You need these:

```bash
# API keys
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
COHERE_API_KEY=...

# Qdrant Cloud
QDRANT_URL=https://YOUR-CLUSTER.qdrant.io:6333
QDRANT_API_KEY=...

# AWS (after you create an IAM user — see step 4)
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_DEFAULT_REGION=ap-southeast-2     # Sydney
S3_BUCKET=findocs-ai-vinay-YYYYMMDD   # must be globally unique

# SEC EDGAR requires identifying yourself per their fair-use policy
# Format: "Your Name your.email@example.com"
SEC_USER_AGENT="Vinay Gottumukkala vinayvarmagottumukkala@gmail.com"
```

## 4. AWS setup

You'll do the deployment side in Week 3, but set this up now so you don't hit blockers later.

1. Create an IAM user with programmatic access. Attach policies: `AmazonS3FullAccess`, `AWSLambda_FullAccess`, `AmazonAPIGatewayAdministrator`, `IAMFullAccess` (you can lock down later).
2. Save the access key ID and secret to `.env`.
3. Create the S3 bucket (one-time):

```bash
aws s3 mb s3://findocs-ai-vinay-$(date +%Y%m%d) --region ap-southeast-2
```

4. Verify:

```bash
aws s3 ls
```

## 5. Qdrant Cloud setup

1. Sign up, create a free-tier cluster (1GB is plenty for this project).
2. Copy the cluster URL and API key into `.env`.
3. Verify connectivity:

```bash
python -c "from qdrant_client import QdrantClient; import os; from dotenv import load_dotenv; load_dotenv(); c = QdrantClient(url=os.environ['QDRANT_URL'], api_key=os.environ['QDRANT_API_KEY']); print(c.get_collections())"
```

You should see `collections=[]` (no collections yet — that's fine).

## 6. Sanity check the setup

```bash
pytest tests/test_smoke.py -v
```

If all green, you're ready to start Day 1 of Week 1.

## Common setup issues

**`ModuleNotFoundError: No module named 'findocs'`** — you forgot `pip install -e ".[dev]"` after creating the venv.

**SEC EDGAR returns 403** — you didn't set `SEC_USER_AGENT` to a real-looking email. SEC requires identification per their fair-use policy.

**Qdrant connection times out** — your `QDRANT_URL` is wrong. It should include `:6333` at the end for the gRPC port, or use HTTP via port 443.

**OpenAI 429 rate limit during indexing** — you're on tier 1. Either upgrade with $5 deposit or add a `time.sleep(0.1)` between batches.
