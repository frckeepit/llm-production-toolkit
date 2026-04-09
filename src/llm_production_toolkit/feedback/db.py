"""SQLite storage layer for feedback data."""

from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime, timedelta, timezone

from llm_production_toolkit.feedback.models import FeedbackEntry

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS feedback (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    prompt_hash TEXT NOT NULL,
    feedback_type TEXT NOT NULL,
    thumbs_value INTEGER,
    rating_value INTEGER,
    text_value TEXT,
    model_name TEXT,
    model_version TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_feedback_created ON feedback(created_at);
CREATE INDEX IF NOT EXISTS idx_feedback_model ON feedback(model_name);
"""


class FeedbackDB:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._conn = sqlite3.connect(db_path)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self):
        self._conn.executescript(SCHEMA_SQL)
        self._conn.commit()

    def insert(self, entry: FeedbackEntry) -> str:
        entry_id = entry.id or str(uuid.uuid4())
        created = entry.created_at or datetime.now(timezone.utc)

        self._conn.execute(
            """INSERT INTO feedback
               (id, session_id, prompt_hash, feedback_type, thumbs_value,
                rating_value, text_value, model_name, model_version, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                entry_id,
                entry.session_id,
                entry.prompt_hash,
                entry.feedback_type.value,
                int(entry.thumbs_value) if entry.thumbs_value is not None else None,
                entry.rating_value,
                entry.text_value,
                entry.model_name,
                entry.model_version,
                created.isoformat(),
            ),
        )
        self._conn.commit()
        return entry_id

    def query_window(
        self, hours: int, model_name: str | None = None
    ) -> list[FeedbackEntry]:
        cutoff = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()

        if model_name:
            rows = self._conn.execute(
                "SELECT * FROM feedback WHERE created_at >= ? AND model_name = ? ORDER BY created_at",
                (cutoff, model_name),
            ).fetchall()
        else:
            rows = self._conn.execute(
                "SELECT * FROM feedback WHERE created_at >= ? ORDER BY created_at",
                (cutoff,),
            ).fetchall()

        return [self._row_to_entry(r) for r in rows]

    def query_all(self) -> list[FeedbackEntry]:
        rows = self._conn.execute("SELECT * FROM feedback ORDER BY created_at").fetchall()
        return [self._row_to_entry(r) for r in rows]

    def _row_to_entry(self, row: sqlite3.Row) -> FeedbackEntry:
        return FeedbackEntry(
            id=row["id"],
            session_id=row["session_id"],
            prompt_hash=row["prompt_hash"],
            feedback_type=row["feedback_type"],
            thumbs_value=bool(row["thumbs_value"]) if row["thumbs_value"] is not None else None,
            rating_value=row["rating_value"],
            text_value=row["text_value"],
            model_name=row["model_name"],
            model_version=row["model_version"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    def close(self):
        self._conn.close()
