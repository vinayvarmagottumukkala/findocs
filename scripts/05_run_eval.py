"""Run the evaluation harness against an indexed collection.

Usage:
    python scripts/05_run_eval.py --strategy fixed
    python scripts/05_run_eval.py --strategy section --rerank --top-k 5
    python scripts/05_run_eval.py --strategy semantic --output eval/results/semantic_baseline.csv

Builds a CSV row per (config, question) with all metrics. Aggregate later
to produce your ablation table.

YOU WILL EXTEND THIS in Week 2 to add the LLM-as-judge metrics.
"""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import click
from rich.console import Console
from rich.progress import track

from findocs.eval.metrics import EvalExample, compute_metrics
from findocs.generate import Answerer
from findocs.retrieve import Retriever

console = Console()


@click.command()
@click.option(
    "--strategy",
    type=click.Choice(["fixed", "section", "semantic"]),
    required=True,
)
@click.option("--rerank", is_flag=True, help="Apply Cohere reranking")
@click.option("--top-k", type=int, default=10)
@click.option(
    "--eval-set",
    type=click.Path(exists=True, path_type=Path),
    default="eval/qa_set.jsonl",
)
@click.option(
    "--output",
    type=click.Path(path_type=Path),
    default=None,
    help="Output CSV path (auto-named if not given)",
)
@click.option("--generate-answers", is_flag=True, help="Also generate answers (costs $)")
def main(
    strategy: str,
    rerank: bool,
    top_k: int,
    eval_set: Path,
    output: Path | None,
    generate_answers: bool,
) -> None:
    # Load eval set
    examples = [EvalExample(**json.loads(line)) for line in eval_set.read_text().splitlines()]
    console.print(f"Loaded {len(examples)} eval examples from {eval_set}")

    # Set up retriever
    retriever = Retriever(
        collection_name=f"findocs_{strategy}",
        use_reranker=rerank,
        rerank_top_n=top_k,
    )
    answerer = Answerer() if generate_answers else None

    # Output path
    config_tag = f"{strategy}_k{top_k}{'_rerank' if rerank else ''}"
    if output is None:
        Path("eval/results").mkdir(parents=True, exist_ok=True)
        output = Path(f"eval/results/{config_tag}_{_timestamp()}.csv")

    fieldnames = [
        "config",
        "question",
        "category",
        "difficulty",
        "recall_at_5",
        "recall_at_10",
        "mrr",
        "n_retrieved",
        "answer",  # only populated if --generate-answers
        "citations_used",
    ]

    with open(output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for ex in track(examples, description=f"Eval {config_tag}"):
            chunks = retriever.retrieve(ex.question, top_k=top_k)
            retrieved_citations = [c.citation_id() for c in chunks]
            scores = compute_metrics(ex, retrieved_citations)

            answer_text = ""
            citations_used = ""
            if answerer:
                ans = answerer.answer(ex.question, chunks)
                answer_text = ans.answer
                citations_used = "|".join(ans.citations_used)

            writer.writerow(
                {
                    "config": config_tag,
                    "question": ex.question,
                    "category": ex.category,
                    "difficulty": ex.difficulty,
                    "recall_at_5": scores.recall_at_5,
                    "recall_at_10": scores.recall_at_10,
                    "mrr": scores.mrr,
                    "n_retrieved": len(chunks),
                    "answer": answer_text,
                    "citations_used": citations_used,
                }
            )

    console.print(f"[green]Wrote results to {output}")
    _print_summary(output)


def _print_summary(output: Path) -> None:
    """Print aggregate metrics."""
    import csv as csvm

    with open(output) as f:
        rows = list(csvm.DictReader(f))
    if not rows:
        return
    n = len(rows)
    recall5 = sum(float(r["recall_at_5"]) for r in rows) / n
    recall10 = sum(float(r["recall_at_10"]) for r in rows) / n
    mrr = sum(float(r["mrr"]) for r in rows) / n
    console.print(f"\n[bold]Aggregate over {n} questions:[/bold]")
    console.print(f"  Recall@5:  {recall5:.3f}")
    console.print(f"  Recall@10: {recall10:.3f}")
    console.print(f"  MRR:       {mrr:.3f}")


def _timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


if __name__ == "__main__":
    main()
