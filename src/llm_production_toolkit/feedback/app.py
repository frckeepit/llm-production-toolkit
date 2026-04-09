"""FastAPI application for feedback collection."""

from __future__ import annotations


def create_app(db_path: str = "feedback.db"):
    """Factory function that returns a configured FastAPI app."""
    try:
        from fastapi import FastAPI
    except ImportError:
        raise ImportError(
            "FastAPI is required for the feedback server. "
            "Install with: pip install llm-production-toolkit[feedback]"
        )

    from llm_production_toolkit.feedback.collector import FeedbackCollector
    from llm_production_toolkit.feedback.models import FeedbackEntry, QualityMetrics

    app = FastAPI(
        title="LLM Feedback Service",
        description="Collect and analyze user feedback on LLM outputs",
        version="0.1.0",
    )
    collector = FeedbackCollector(db_path)

    @app.post("/feedback", response_model=dict)
    async def submit_feedback(entry: FeedbackEntry):
        entry_id = collector.record(entry)
        return {"id": entry_id, "status": "recorded"}

    @app.get("/metrics", response_model=QualityMetrics)
    async def get_metrics(window_hours: int = 24, model_name: str | None = None):
        return collector.get_metrics(window_hours=window_hours, model_name=model_name)

    @app.get("/alerts")
    async def get_alerts():
        alerts = collector.check_alerts()
        return {"alerts": [a.model_dump(mode="json") for a in alerts]}

    @app.get("/health")
    async def health():
        return {"status": "ok", "service": "llm-feedback"}

    return app
