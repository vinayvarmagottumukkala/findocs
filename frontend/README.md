# Next.js frontend

You're already comfortable with Next.js from your Divercity project, so this is mostly a layout exercise. Aim for clean, minimal, fast.

## Stack

- Next.js 14+ App Router
- Tailwind CSS for styling
- `lucide-react` for icons
- Deploy to Vercel (free hobby tier)

## Scaffold

```bash
cd frontend
npx create-next-app@latest . --typescript --tailwind --app --no-src-dir --import-alias "@/*"
npm install lucide-react
```

## Pages

A single-page app is enough:

```
frontend/
├── app/
│   ├── layout.tsx
│   ├── page.tsx               ← main query interface
│   ├── globals.css
│   └── api/
│       └── query/route.ts     ← proxies to AWS Lambda
├── components/
│   ├── QueryInput.tsx
│   ├── AnswerDisplay.tsx
│   ├── CitationCard.tsx
│   └── ExampleQuestions.tsx
└── .env.local                  ← AWS_API_URL
```

## Key components

### `QueryInput.tsx`
- Big text input with placeholder "Ask about any 10-K from 50 S&P 500 companies..."
- Settings panel (collapsible): chunking strategy (fixed/section/semantic), reranker toggle, top_k slider
- Submit button

### `AnswerDisplay.tsx`
- Renders the answer with citation tags styled as clickable pills
- Clicking a citation scrolls to the corresponding `CitationCard`
- Loading state with skeleton while waiting

### `CitationCard.tsx`
- Shows: ticker badge, fiscal year, section name, similarity score, retrieved text
- Expandable to show full chunk
- "Open filing on SEC.gov" link

### `ExampleQuestions.tsx`
- Six pre-canned questions covering the four eval categories
- Click to populate the input and submit

## API route

The `app/api/query/route.ts` proxies requests to your AWS Lambda. Reason for the proxy: keeps your Lambda URL out of client-side code and lets you add per-IP rate limiting at the Vercel edge.

```typescript
// app/api/query/route.ts
import { NextRequest, NextResponse } from 'next/server';

export async function POST(request: NextRequest) {
  const body = await request.json();
  const response = await fetch(process.env.AWS_API_URL!, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
```

## Styling notes

Going for the "Linear/Vercel aesthetic" you mentioned:
- Dark mode default, with a subtle gradient background
- Generous whitespace
- One accent color (try `oklch(0.7 0.18 240)` — a calm blue)
- Inter or Geist font (Geist is now bundled with Next.js)
- Citation pills should look like inline badges, not link underlines

## Deployment

```bash
cd frontend
vercel
# Follow prompts. First deploy creates the project.
# Set AWS_API_URL in Vercel dashboard → Project Settings → Environment Variables
vercel --prod
```

Your live URL will look like `findocs-ai-vinay.vercel.app`. Add it to:
- Your CV
- Your LinkedIn projects section
- Your portfolio site
- The Lambda CORS allowlist (replace the `*` in the handler)
