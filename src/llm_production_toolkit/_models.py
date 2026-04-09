"""Shared base models used across modules."""

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field

from llm_production_toolkit._version import __version__


class ScoreBand(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

    @classmethod
    def from_score(cls, score: float) -> "ScoreBand":
        if score >= 0.8:
            return cls.HIGH
        elif score >= 0.5:
            return cls.MEDIUM
        return cls.LOW


class ScoredItem(BaseModel):
    text: str
    score: float = Field(ge=0.0, le=1.0)
    band: ScoreBand


class ReportMetadata(BaseModel):
    toolkit_version: str = __version__
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    module: str
