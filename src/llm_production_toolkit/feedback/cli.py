"""CLI for feedback service."""

import typer

app = typer.Typer(no_args_is_help=True)


@app.command()
def start(
    host: str = typer.Option("127.0.0.1", help="Host to bind to"),
    port: int = typer.Option(8100, help="Port to bind to"),
    db_path: str = typer.Option("feedback.db", help="Path to SQLite database"),
):
    """Start the feedback collection server."""
    try:
        import uvicorn
    except ImportError:
        typer.echo(
            "FastAPI/uvicorn required. Install with: pip install llm-production-toolkit[feedback]"
        )
        raise typer.Exit(1)

    from llm_production_toolkit.feedback.app import create_app

    feedback_app = create_app(db_path)
    uvicorn.run(feedback_app, host=host, port=port)


@app.command()
def metrics(
    db_path: str = typer.Option("feedback.db", help="Path to SQLite database"),
    window: int = typer.Option(24, help="Time window in hours"),
):
    """Show current quality metrics."""
    from rich.console import Console

    from llm_production_toolkit.feedback.collector import FeedbackCollector

    console = Console()
    collector = FeedbackCollector(db_path)
    m = collector.get_metrics(window_hours=window)
    console.print(f"[bold]Feedback Metrics[/] (last {window}h)")
    console.print(f"  Total feedback: {m.total_feedback}")
    console.print(f"  Satisfaction rate: {m.satisfaction_rate:.1%}")
    if m.average_rating is not None:
        console.print(f"  Average rating: {m.average_rating:.2f}/5")
    console.print(f"  Trend: {m.rating_trend:+.3f}")
    if m.degradation_alert:
        console.print(f"  [red]ALERT: {m.alert_message}[/]")
