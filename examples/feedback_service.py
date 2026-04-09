"""Example: Collect and analyze feedback on LLM outputs.

Run the server:
    llm-toolkit feedback start --port 8100

Or use the Python API directly (no server needed):
"""

from datetime import datetime, timedelta, timezone

from llm_production_toolkit.feedback import FeedbackCollector, FeedbackEntry, FeedbackType


def main():
    collector = FeedbackCollector("example_feedback.db")

    print("Recording sample feedback...")
    now = datetime.now(timezone.utc)

    # Simulate feedback over the last few hours
    entries = [
        FeedbackEntry(
            session_id="user-1", prompt_hash="q1",
            feedback_type=FeedbackType.THUMBS, thumbs_value=True,
            model_name="gpt-4", created_at=now - timedelta(hours=3),
        ),
        FeedbackEntry(
            session_id="user-2", prompt_hash="q2",
            feedback_type=FeedbackType.RATING, rating_value=5,
            model_name="gpt-4", created_at=now - timedelta(hours=2),
        ),
        FeedbackEntry(
            session_id="user-3", prompt_hash="q3",
            feedback_type=FeedbackType.THUMBS, thumbs_value=True,
            model_name="gpt-4", created_at=now - timedelta(hours=1),
        ),
        FeedbackEntry(
            session_id="user-4", prompt_hash="q4",
            feedback_type=FeedbackType.RATING, rating_value=4,
            model_name="gpt-4", created_at=now - timedelta(minutes=30),
        ),
        FeedbackEntry(
            session_id="user-5", prompt_hash="q5",
            feedback_type=FeedbackType.THUMBS, thumbs_value=False,
            model_name="gpt-4", created_at=now - timedelta(minutes=10),
        ),
    ]

    for entry in entries:
        collector.record(entry)
    print(f"Recorded {len(entries)} feedback entries.")

    # Check metrics
    metrics = collector.get_metrics(window_hours=24)
    print("\nMetrics (last 24h):")
    print(f"  Total feedback: {metrics.total_feedback}")
    print(f"  Satisfaction rate: {metrics.satisfaction_rate:.0%}")
    if metrics.average_rating is not None:
        print(f"  Average rating: {metrics.average_rating:.1f}/5")
    print(f"  Rating trend: {metrics.rating_trend:+.3f}")
    print(f"  Degradation alert: {metrics.degradation_alert}")

    # Check alerts
    alerts = collector.check_alerts()
    if alerts:
        for a in alerts:
            print(f"\n  ALERT: {a.alert_message}")
    else:
        print("\n  No alerts.")

    collector.close()

    # Clean up example db
    import os
    os.unlink("example_feedback.db")
    print("\nExample complete (database cleaned up).")


if __name__ == "__main__":
    main()
