"""Data models for production readiness assessment."""

from pydantic import BaseModel, Field

from llm_production_toolkit._models import ReportMetadata


class CategoryScore(BaseModel):
    category: str
    display_name: str
    items: list[tuple[str, int]] = Field(default_factory=list)
    raw_score: float = 0.0
    max_score: float = 0.0
    percentage: float = 0.0


class ReadinessReport(BaseModel):
    overall_score: float = Field(ge=0.0, le=100.0)
    band: str
    category_scores: list[CategoryScore]
    recommendations: list[str]
    metadata: ReportMetadata
