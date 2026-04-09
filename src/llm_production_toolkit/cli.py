"""Root CLI — mounts all sub-module CLIs as Typer sub-commands."""

import typer

from llm_production_toolkit._version import __version__

app = typer.Typer(
    name="llm-toolkit",
    help="LLM Production Toolkit — evaluate, monitor, and ensure safety of LLM deployments.",
    no_args_is_help=True,
)


def version_callback(value: bool):
    if value:
        typer.echo(f"llm-production-toolkit {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", "-v", callback=version_callback, is_eager=True,
        help="Show version and exit.",
    ),
):
    pass


# Lazy-register sub-CLIs to avoid loading heavy dependencies on every invocation
def _register():
    from llm_production_toolkit.bias.cli import app as bias_app
    from llm_production_toolkit.compliance.cli import app as compliance_app
    from llm_production_toolkit.feedback.cli import app as feedback_app
    from llm_production_toolkit.hallucination.cli import app as hallucination_app
    from llm_production_toolkit.readiness.cli import app as readiness_app

    app.add_typer(readiness_app, name="readiness", help="Production readiness assessment")
    app.add_typer(compliance_app, name="compliance", help="AI compliance mapping")
    app.add_typer(feedback_app, name="feedback", help="Production feedback loop")
    app.add_typer(hallucination_app, name="hallucination", help="Hallucination grounding check")
    app.add_typer(bias_app, name="bias", help="Bias evaluation pipeline")


_register()
