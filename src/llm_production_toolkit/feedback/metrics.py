"""Quality metrics computation from feedback data."""

from __future__ import annotations

from datetime import datetime, timezone

from llm_production_toolkit.feedback.models import AlertConfig, FeedbackEntry, QualityMetrics


def compute_metrics(
    entries: list[FeedbackEntry],
    window_start: datetime,
    window_end: datetime,
    alert_config: AlertConfig | None = None,
) -> QualityMetrics:
    config = alert_config or AlertConfig()

    total = len(entries)
    satisfaction = _compute_satisfaction(entries)
    avg_rating = _compute_average_rating(entries)
    trend = _compute_trend(entries)

    alert = False
    alert_msg = None

    if total >= config.min_samples:
        if satisfaction < config.satisfaction_floor:
            alert = True
            alert_msg = (
                f"Satisfaction rate {satisfaction:.1%} is below "
                f"floor of {config.satisfaction_floor:.1%}"
            )
        elif avg_rating is not None and avg_rating < config.rating_floor:
            alert = True
            alert_msg = (
                f"Average rating {avg_rating:.2f} is below "
                f"floor of {config.rating_floor:.1f}"
            )
        elif trend < -0.1:
            alert = True
            alert_msg = f"Quality trend is declining: {trend:+.3f}"

    return QualityMetrics(
        period_start=window_start,
        period_end=window_end,
        total_feedback=total,
        satisfaction_rate=satisfaction,
        average_rating=avg_rating,
        rating_trend=trend,
        degradation_alert=alert,
        alert_message=alert_msg,
    )


def _compute_satisfaction(entries: list[FeedbackEntry]) -> float:
    thumbs = [e for e in entries if e.thumbs_value is not None]
    if not thumbs:
        return 0.0
    positive = sum(1 for e in thumbs if e.thumbs_value)
    return positive / len(thumbs)


def _compute_average_rating(entries: list[FeedbackEntry]) -> float | None:
    ratings = [e.rating_value for e in entries if e.rating_value is not None]
    if not ratings:
        return None
    return sum(ratings) / len(ratings)


def _compute_trend(entries: list[FeedbackEntry]) -> float:
    """Compute simple linear trend of ratings over time. Returns slope."""
    rated = [
        e for e in entries
        if e.rating_value is not None and e.created_at is not None
    ]
    if len(rated) < 2:
        return 0.0

    now = datetime.now(timezone.utc)
    xs = []
    ys = []
    for e in rated:
        # x = hours ago (negative = older)
        delta = (e.created_at.replace(tzinfo=timezone.utc) if e.created_at.tzinfo is None else e.created_at) - now
        xs.append(delta.total_seconds() / 3600)
        ys.append(float(e.rating_value))

    n = len(xs)
    x_mean = sum(xs) / n
    y_mean = sum(ys) / n
    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    denominator = sum((x - x_mean) ** 2 for x in xs)

    if denominator == 0:
        return 0.0

    return numerator / denominator
