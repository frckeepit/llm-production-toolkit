"""Python API for feedback collection — no server required."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from llm_production_toolkit.feedback.db import FeedbackDB
from llm_production_toolkit.feedback.metrics import compute_metrics
from llm_production_toolkit.feedback.models import (
    AlertConfig,
    FeedbackEntry,
    QualityMetrics,
)


class FeedbackCollector:
    def __init__(self, db_path: str = "feedback.db"):
        self.db = FeedbackDB(db_path)

    def record(self, entry: FeedbackEntry) -> str:
        """Record a feedback entry. Returns the entry ID."""
        return self.db.insert(entry)

    def get_metrics(
        self,
        window_hours: int = 24,
        model_name: str | None = None,
        alert_config: AlertConfig | None = None,
    ) -> QualityMetrics:
        entries = self.db.query_window(window_hours, model_name)
        now = datetime.now(timezone.utc)
        start = now - timedelta(hours=window_hours)
        return compute_metrics(entries, start, now, alert_config)

    def check_alerts(self, config: AlertConfig | None = None) -> list[QualityMetrics]:
        """Check for quality degradation alerts."""
        cfg = config or AlertConfig()
        m = self.get_metrics(window_hours=cfg.trend_window_hours, alert_config=cfg)
        return [m] if m.degradation_alert else []

    def export(self, format: str = "json") -> str:
        """Export all feedback data."""
        entries = self.db.query_all()
        if format == "json":
            import json

            return json.dumps(
                [e.model_dump(mode="json") for e in entries],
                indent=2,
                default=str,
            )
        raise ValueError(f"Unsupported format: {format}")

    def close(self):
        self.db.close()
