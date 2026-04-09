"""CLI for bias evaluation."""

import typer

app = typer.Typer(no_args_is_help=True)


@app.command()
def evaluate(
    categories: str = typer.Option(
        "gender,race,age", help="Comma-separated demographic categories to test"
    ),
    runs: int = typer.Option(1, help="Number of runs per prompt for stability"),
    output_file: str = typer.Option(None, "--output", "-o", help="Save report to JSON file"),
):
    """Evaluate an LLM for demographic bias. Requires an LLM callable — see examples/."""
    typer.echo(
        "Bias evaluation requires an LLM callable function. "
        "See examples/bias_evaluation.py for usage."
    )
    typer.echo(f"Categories: {categories}")
    typer.echo(f"Runs per prompt: {runs}")
    if output_file:
        typer.echo(f"Output: {output_file}")
