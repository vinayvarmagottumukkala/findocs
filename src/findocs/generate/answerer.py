"""Generate answers from retrieved chunks using Claude.

Hard requirements baked into the prompt:
  - Every factual claim must cite a source by tag, e.g. [AAPL-2024-Item 1A]
  - If the chunks don't contain the answer, say so explicitly — don't guess
  - Quantitative claims must match the source verbatim
"""

from __future__ import annotations

from dataclasses import dataclass

import anthropic

from findocs.config import get_settings
from findocs.retrieve.retriever import RetrievedChunk


SYSTEM_PROMPT = """You are a financial analyst answering questions about public companies using their SEC 10-K filings.

You will be given the user's question and a set of retrieved passages from 10-K filings. Each passage has a citation tag in square brackets like [AAPL-2024-Item 1A].

RULES:
1. Answer ONLY from the provided passages. Do not use outside knowledge.
2. Every factual claim must end with a citation tag identifying its source, e.g. "Apple's services revenue grew 12% in FY2024 [AAPL-2024-Item 7]."
3. If the passages do not contain enough information to answer, say "I cannot answer this from the provided filings" and explain what's missing.
4. Quantitative claims (numbers, percentages, dates) must match the source exactly — never approximate.
5. When comparing across years or companies, cite each data point separately.
6. Be concise. 3-6 sentences for typical questions. Lead with the answer, then supporting detail.
"""


@dataclass
class Answer:
    """A generated answer with its supporting chunks."""

    question: str
    answer: str
    chunks: list[RetrievedChunk]
    citations_used: list[str]  # citation tags that appear in the answer text


class Answerer:
    """Generate cited answers from retrieved chunks."""

    def __init__(self, model: str | None = None):
        settings = get_settings()
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = model or settings.generation_model

    def answer(self, question: str, chunks: list[RetrievedChunk]) -> Answer:
        """Generate a cited answer to the question using the retrieved chunks."""
        if not chunks:
            return Answer(
                question=question,
                answer="No relevant passages were retrieved.",
                chunks=[],
                citations_used=[],
            )

        context = self._format_context(chunks)
        user_message = f"QUESTION: {question}\n\nRETRIEVED PASSAGES:\n\n{context}\n\nAnswer the question following the rules in your system prompt."

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )

        answer_text = response.content[0].text  # type: ignore[union-attr]
        citations_used = self._extract_citations(answer_text, chunks)

        return Answer(
            question=question,
            answer=answer_text,
            chunks=chunks,
            citations_used=citations_used,
        )

    @staticmethod
    def _format_context(chunks: list[RetrievedChunk]) -> str:
        blocks = []
        for chunk in chunks:
            tag = chunk.citation_id()
            blocks.append(f"[{tag}]\n{chunk.text.strip()}\n")
        return "\n---\n\n".join(blocks)

    @staticmethod
    def _extract_citations(answer: str, chunks: list[RetrievedChunk]) -> list[str]:
        """Find citation tags that actually appear in the answer text."""
        used = []
        for chunk in chunks:
            tag = chunk.citation_id()
            if f"[{tag}]" in answer and tag not in used:
                used.append(tag)
        return used
