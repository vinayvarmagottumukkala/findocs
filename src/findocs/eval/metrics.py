"""Evaluation metrics for the RAG system.

Three families of metrics:
  - Retrieval: did we get the right passages? (recall@k, MRR)
  - Citation: did the answer cite valid passages that actually support it?
  - Answer quality: faithfulness (LLM-as-judge) and answer relevance

YOU WILL IMPLEMENT the LLM-as-judge metrics in Week 2, Day 10. The retrieval
metrics below are fully implemented and you can use them immediately.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EvalExample:
    """One eval question with ground truth."""

    question: str
    expected_answer: str
    # List of citation tags (e.g. "AAPL-2024-Item 7") whose source passages
    # contain the answer. At least one of these should appear in retrieved chunks.
    expected_citations: list[str]
    category: str  # factual / yoy_comparison / cross_company / synthesis
    difficulty: str  # easy / medium / hard


@dataclass
class RetrievalScore:
    recall_at_5: float
    recall_at_10: float
    mrr: float


def retrieval_recall_at_k(
    retrieved_citations: list[str], expected_citations: list[str], k: int
) -> float:
    """Fraction of expected citations that appear in the top-k retrieved."""
    if not expected_citations:
        return 0.0
    top_k = retrieved_citations[:k]
    found = sum(1 for cite in expected_citations if cite in top_k)
    return found / len(expected_citations)


def reciprocal_rank(retrieved_citations: list[str], expected_citations: list[str]) -> float:
    """Reciprocal rank of the first expected citation found in retrieved list."""
    for i, cite in enumerate(retrieved_citations, 1):
        if cite in expected_citations:
            return 1.0 / i
    return 0.0


def compute_metrics(
    example: EvalExample,
    retrieved_citations: list[str],
) -> RetrievalScore:
    """Compute retrieval metrics for one example."""
    return RetrievalScore(
        recall_at_5=retrieval_recall_at_k(retrieved_citations, example.expected_citations, 5),
        recall_at_10=retrieval_recall_at_k(retrieved_citations, example.expected_citations, 10),
        mrr=reciprocal_rank(retrieved_citations, example.expected_citations),
    )


# === Stubs for Week 2 implementation ===


def faithfulness(answer: str, retrieved_chunks: list[str]) -> float:
    """LLM-as-judge: does the answer contradict its cited sources?

    Implementation plan for Week 2:
      1. For each sentence in `answer`, identify cited chunks (parse [TAG]).
      2. Use Claude to judge: "Does this sentence follow from the cited
         chunks, or does it contradict them or introduce information not
         present?" — return label per sentence.
      3. faithfulness = fraction of sentences labeled "follows".

    See `ragas.metrics.faithfulness` for reference implementation, or write
    your own with a simple Claude prompt. Writing your own makes the
    interview story stronger.
    """
    raise NotImplementedError("Implement in Week 2, Day 10.")


def citation_accuracy(answer: str, retrieved_chunks: list[dict]) -> float:
    """Do the citation tags in the answer correspond to real retrieved chunks,
    and do those chunks actually support the claim they're cited for?

    Implementation plan for Week 2:
      1. Extract all [TAG] citations from the answer.
      2. For each (sentence, tag) pair, check:
         a. Does the tag exist in retrieved_chunks?
         b. Does the cited chunk's text actually support the claim?
            (LLM-as-judge OR a simple substring/semantic match.)
      3. citation_accuracy = fraction of citations that pass both checks.
    """
    raise NotImplementedError("Implement in Week 2, Day 10.")
