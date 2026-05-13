# AWS Lambda deployment

You'll do this in Week 3. The Lambda function exposes a single `POST /query` endpoint that the Next.js frontend calls.

## Architecture

```
Vercel (Next.js) → API Gateway HTTP API → Lambda → Qdrant + Anthropic + Cohere
```

## Why HTTP API instead of REST API

API Gateway HTTP API is cheaper (~$1/million requests vs ~$3.50/million for REST) and faster to set up. You don't need REST features (request validation, transformations) for a single-endpoint demo.

## Lambda handler

See `handler.py` in this directory — it's a thin wrapper around the existing `Retriever` and `Answerer` classes. The same code that runs locally runs in Lambda.

## Packaging

The challenge: Lambda zip packages can't exceed 250MB unzipped. Our dependencies (qdrant-client, anthropic, openai, cohere) are large.

Two approaches:

### Option A — Container image (recommended)

Lambda supports container images up to 10GB. Build with the AWS Python base image:

```bash
cd lambda
docker build -t findocs-lambda .
docker tag findocs-lambda:latest <YOUR_ACCOUNT>.dkr.ecr.ap-southeast-2.amazonaws.com/findocs-lambda:latest
aws ecr get-login-password --region ap-southeast-2 | docker login --username AWS --password-stdin <YOUR_ACCOUNT>.dkr.ecr.ap-southeast-2.amazonaws.com
docker push <YOUR_ACCOUNT>.dkr.ecr.ap-southeast-2.amazonaws.com/findocs-lambda:latest
```

Then create the Lambda function pointing to this image.

### Option B — Zip with layers

If you want to avoid Docker, use Lambda Layers for the heavy dependencies. There's a community `aws-lambda-python-relic-extension` and you can build your own layer. More fiddly than the container approach.

## Step-by-step deployment

1. **Build and push the container image** (see Option A above).
2. **Create the Lambda function:**
   - Runtime: Container image
   - Image URI: from your ECR repo
   - Memory: 512MB (room for embeddings)
   - Timeout: 30 seconds
   - Environment variables: same as your local `.env` (use Lambda's encrypted env vars)
3. **Create the HTTP API in API Gateway:**
   - Create new HTTP API
   - Add integration: Lambda → your function
   - Add route: `POST /query`
   - CORS: allow `https://your-vercel-app.vercel.app` (you'll add this after deploy)
4. **Test the endpoint:**

```bash
curl -X POST https://YOUR-API.execute-api.ap-southeast-2.amazonaws.com/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What was Apple revenue in 2024?", "strategy": "fixed", "rerank": false, "top_k": 8}'
```

5. **Add rate limiting (important):** in API Gateway, set throttle to 10 req/s burst, 5 req/s sustained. This caps your worst-case cost if the demo goes viral.

## Lambda environment variables to set

Copy all values from your `.env` to Lambda's env vars (Configuration → Environment variables):

- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `COHERE_API_KEY`
- `QDRANT_URL`
- `QDRANT_API_KEY`
- `SEC_USER_AGENT` (just for completeness)
- `EMBEDDING_MODEL`
- `GENERATION_MODEL`
- `RERANKER_MODEL`

## Cost estimate at typical demo traffic

For ~1000 queries/month (light demo traffic):
- Lambda compute: <$1
- API Gateway: <$0.01
- Qdrant Cloud: free tier
- OpenAI embeddings (query side only): <$0.10
- Cohere rerank: free tier
- Anthropic Claude (~1500 input tokens, 300 output per query): ~$5

Total: ~$6/month. If demo goes viral and gets 10x traffic, ~$60. The rate limit in step 5 protects you from runaway.
