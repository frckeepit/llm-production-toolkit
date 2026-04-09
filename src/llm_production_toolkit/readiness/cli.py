"""CLI for production readiness assessment."""

import json
from pathlib import Path

import typer
from rich.console import Console

app = typer.Typer(no_args_is_help=True)


@app.command()
def assess(
    interactive: bool = typer.Option(True, help="Run interactive assessment"),
    answers_file: str = typer.Option(None, "--answers", "-a", help="JSON file with answers"),
    output_file: str = typer.Option(None, "--output", "-o", help="Save report to file"),
    format: str = typer.Option("markdown", "--format", "-f", help="Output format: markdown|json"),
):
    """Assess production readiness of your LLM deployment."""
    from llm_production_toolkit.readiness.assessor import ReadinessAssessor

    console = Console()
    assessor = ReadinessAssessor()

    if answers_file:
        answers = json.loads(Path(answers_file).read_text())
        report = assessor.assess_from_answers(answers)
    elif interactive:
        report = assessor.assess_interactive()
    else:
        console.print("[red]Provide --answers or use interactive mode[/]")
        raise typer.Exit(1)

    rendered = assessor.generate_report(report, format=format)

    if output_file:
        Path(output_file).write_text(rendered)
        console.print(f"Report saved to {output_file}")
    else:
        console.print(rendered)
