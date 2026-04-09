"""Tests for feedback collection module."""

import os
import tempfile
from datetime import datetime, timedelta, timezone

import pytest

from llm_production_toolkit.feedback.collector import FeedbackCollector
from llm_production_toolkit.feedback.metrics import compute_metrics
from llm_production_toolkit.feedback.models import AlertConfig, FeedbackEntry, FeedbackType


@pytest.fixture
def collector():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    c = FeedbackCollector(path)
    yield c
    c.close()
    os.unlink(path)


@pytest.fixture
def sample_entries():
    now = datetime.now(timezone.utc)
    return [
        FeedbackEntry(
            session_id="s1",
            prompt_hash="h1",
            feedback_type=FeedbackType.THUMBS,
            thumbs_value=True,
            created_at=now - timedelta(hours=2),
        ),
        FeedbackEntry(
            session_id="s2",
            prompt_hash="h2",
            feedback_type=FeedbackType.THUMBS,
            thumbs_value=False,
            created_at=now - timedelta(hours=1),
        ),
        FeedbackEntry(
            session_id="s3",
            prompt_hash="h3",
            feedback_type=FeedbackType.RATING,
            rating_value=4,
            created_at=now - timedelta(minutes=30),
        ),
        FeedbackEntry(
            session_id="s4",
            prompt_hash="h4",
            feedback_type=FeedbackType.RATING,
            rating_value=5,
            created_at=now - timedelta(minutes=10),
        ),
    ]


def test_record_and_retrieve(collector, sample_entries):
    for entry in sample_entries:
        entry_id = collector.record(entry)
        assert entry_id is not None


def test_metrics_empty(collector):
    m = collector.get_metrics()
    assert m.total_feedback == 0
    assert m.satisfaction_rate == 0.0
    assert m.degradation_alert is False


def test_metrics_with_data(collector, sample_entries):
    for entry in sample_entries:
        collector.record(entry)
    m = collector.get_metrics(window_hours=24)
    assert m.total_feedback == 4
    assert m.satisfaction_rate == 0.5  # 1 positive, 1 negative thumbs
    assert m.average_rating == 4.5


def test_degradation_alert(collector):
    now = datetime.now(timezone.utc)
    # Record many negative entries
    for i in range(15):
        collector.record(
            FeedbackEntry(
                session_id=f"s{i}",
                prompt_hash=f"h{i}",
                feedback_type=FeedbackType.THUMBS,
                thumbs_value=False,
                created_at=now - timedelta(minutes=i),
            )
        )
    config = AlertConfig(satisfaction_floor=0.7, min_samples=10)
    alerts = collector.check_alerts(config)
    assert len(alerts) == 1
    assert alerts[0].degradation_alert is True


def test_no_alert_below_min_samples(collector):
    now = datetime.now(timezone.utc)
    for i in range(3):
        collector.record(
            FeedbackEntry(
                session_id=f"s{i}",
                prompt_hash=f"h{i}",
                feedback_type=FeedbackType.THUMBS,
                thumbs_value=False,
                created_at=now - timedelta(minutes=i),
            )
        )
    config = AlertConfig(min_samples=10)
    alerts = collector.check_alerts(config)
    assert len(alerts) == 0


def test_export_json(collector, sample_entries):
    for entry in sample_entries:
        collector.record(entry)
    exported = collector.export(format="json")
    assert "s1" in exported
    assert "s4" in exported


def test_compute_metrics_empty():
    now = datetime.now(timezone.utc)
    m = compute_metrics([], now - timedelta(hours=24), now)
    assert m.total_feedback == 0
    assert m.satisfaction_rate == 0.0
