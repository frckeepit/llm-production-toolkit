"""Data models for feedback collection and metrics."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class FeedbackType(str, Enum):
    THUMBS = "thumbs"
    RATING = "rating"
    TEXT = "text"


class FeedbackEntry(BaseModel):
    id: str | None = None
    session_id: str
    prompt_hash: str
    feedback_type: FeedbackType
    thumbs_value: bool | None = None
    rating_value: int | None = Field(None, ge=1, le=5)
    text_value: str | None = None
    model_name: str | None = None
    model_version: str | None = None
    created_at: datetime | None = None


class QualityMetrics(BaseModel):
    period_start: datetime
    period_end: datetime
    total_feedback: int
    satisfaction_rate: float
    average_rating: float | None
    rating_trend: float
    degradation_alert: bool
    alert_message: str | None = None


class AlertConfig(BaseModel):
    satisfaction_floor: float = 0.7
    rating_floor: float = 3.0
    trend_window_hours: int = 24
    min_samples: int = 10
