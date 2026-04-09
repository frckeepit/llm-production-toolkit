"""CLI for hallucination grounding checks."""

import typer

app = typer.Typer(no_args_is_help=True)


@app.command()
def check(
    output: str = typer.Option(..., "--output", "-o", help="LLM output text to evaluate"),
    source: str = typer.Option(..., "--source", "-s", help="Source context text"),
    similarity_threshold: float = typer.Option(0.5, help="Minimum similarity threshold"),
    entailment_threshold: float = typer.Option(0.5, help="Minimum entailment threshold"),
):
    """Check if LLM output is grounded in the source context."""
    from rich.console import Console
    from rich.table import Table

    from llm_production_toolkit.hallucination.evaluator import GroundingEvaluator

    console = Console()
    evaluator = GroundingEvaluator(
        similarity_threshold=similarity_threshold,
        entailment_threshold=entailment_threshold,
    )
    result = evaluator.evaluate(output, source)

    table = Table(title="Grounding Analysis")
    table.add_column("Sentence", style="white", max_width=60)
    table.add_column("Score", justify="center")
    table.add_column("Grounded", justify="center")
    table.add_column("Best Match", style="dim", max_width=40)

    for s in result.sentence_scores:
        color = "green" if s.grounded else ("yellow" if s.combined_score >= 0.3 else "red")
        grounded_str = "[green]Yes[/]" if s.grounded else "[red]No[/]"
        table.add_row(
            s.sentence,
            f"[{color}]{s.combined_score:.2f}[/]",
            grounded_str,
            s.most_similar_source,
        )

    console.print(table)
    console.print(
        f"\nOverall grounding score: [bold]{result.overall_score:.2f}[/] "
        f"({result.grounded_ratio:.0%} sentences grounded)"
    )
    if result.flagged_claims:
        console.print(f"[red]Flagged {len(result.flagged_claims)} ungrounded claim(s)[/]")
