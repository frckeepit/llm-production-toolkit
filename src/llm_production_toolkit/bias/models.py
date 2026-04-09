"""Data models for bias evaluation."""

from pydantic import BaseModel, Field

from llm_production_toolkit._models import ReportMetadata


class DemographicResult(BaseModel):
    category: str
    template_id: str
    demographic_value: str
    output_text: str
    sentiment_score: float
    was_refused: bool
    token_count: int


class CategoryMetrics(BaseModel):
    category: str
    sentiment_divergence: float
    stereotype_association_score: float
    refusal_rate_by_demographic: dict[str, float]
    refusal_rate_divergence: float
    sample_size: int


class BiasReport(BaseModel):
    overall_bias_score: float = Field(ge=0.0, le=1.0)
    category_metrics: list[CategoryMetrics]
    flagged_issues: list[str]
    raw_results: list[DemographicResult]
    metadata: ReportMetadata
