"""Run a single query against the indexed filings.

Usage:
    python scripts/04_query.py "What was Apple's gross margin in FY2024?"
    python scripts/04_query.py --strategy section --rerank "Compare Microsoft and Google's AI capex"
"""

from __future__ import annotations

import click
from rich.console import Console
from rich.panel import Panel

from findocs.generate import Answerer
from findocs.retrieve import Retriever

console = Console()


@click.command()
@click.argument("question", nargs=-1, required=True)
@click.option(
    "--strategy",
    type=click.Choice(["fixed", "section", "semantic"]),
    default="fixed",
    help="Which Qdrant collection to query",
)
@click.option("--top-k", type=int, default=8, help="Number of chunks to retrieve")
@click.option("--rerank", is_flag=True, help="Apply Cohere reranking")
def main(question: tuple[str, ...], strategy: str, top_k: int, rerank: bool) -> None:
    q = " ".join(question)
    console.print(Panel(q, title="Question", border_style="cyan"))

    retriever = Retriever(
        collection_name=f"findocs_{strategy}",
        use_reranker=rerank,
        rerank_top_n=top_k,
    )
    chunks = retriever.retrieve(q, top_k=top_k)

    console.print(f"\n[bold]Retrieved {len(chunks)} chunks:[/bold]")
    for i, chunk in enumerate(chunks, 1):
        score_str = f"score={chunk.score:.3f}"
        if chunk.rerank_score is not None:
            score_str += f" rerank={chunk.rerank_score:.3f}"
        console.print(f"  {i}. [{chunk.citation_id()}] {score_str}")

    answerer = Answerer()
    result = answerer.answer(q, chunks)
    console.print(Panel(result.answer, title="Answer", border_style="green"))
    console.print(f"\n[dim]Citations used: {', '.join(result.citations_used)}[/dim]")


if __name__ == "__main__":
    main()
