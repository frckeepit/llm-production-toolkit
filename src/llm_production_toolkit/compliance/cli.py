"""CLI for compliance mapping."""

import json
from pathlib import Path

import typer
from rich.console import Console

app = typer.Typer(no_args_is_help=True)


@app.command()
def report(
    readiness_file: str = typer.Option(None, "--readiness", help="Readiness report JSON file"),
    hallucination_file: str = typer.Option(
        None, "--hallucination", help="Hallucination result JSON file"
    ),
    bias_file: str = typer.Option(None, "--bias", help="Bias report JSON file"),
    output_file: str = typer.Option(None, "--output", "-o", help="Save report to file"),
    format: str = typer.Option("markdown", "--format", "-f", help="Output format: markdown|json"),
):
    """Generate a compliance report from evaluation results."""
    from llm_production_toolkit.compliance.mapper import ComplianceMapper
    from llm_production_toolkit.hallucination.models import GroundingResult
    from llm_production_toolkit.readiness.models import ReadinessReport

    console = Console()

    hallucination_result = None
    bias_report = None
    readiness_report = None

    if hallucination_file:
        hallucination_result = GroundingResult.model_validate_json(
            Path(hallucination_file).read_text()
        )
    if readiness_file:
        readiness_report = ReadinessReport.model_validate_json(Path(readiness_file).read_text())
    if bias_file:
        data = json.loads(Path(bias_file).read_text())
        from llm_production_toolkit.bias.models import BiasReport

        bias_report = BiasReport.model_validate(data)

    mapper = ComplianceMapper()
    compliance_report = mapper.map(
        hallucination_result=hallucination_result,
        bias_report=bias_report,
        readiness_report=readiness_report,
    )

    rendered = mapper.generate_report(compliance_report, format=format)

    if output_file:
        Path(output_file).write_text(rendered)
        console.print(f"Report saved to {output_file}")
    else:
        console.print(rendered)
