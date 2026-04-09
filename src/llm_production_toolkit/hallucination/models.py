"""Data models for hallucination grounding evaluation."""

from pydantic import BaseModel, Field

from llm_production_toolkit._models import ReportMetadata


class SentenceScore(BaseModel):
    sentence: str
    similarity_score: float = Field(ge=0.0, le=1.0)
    entailment_score: float = Field(ge=0.0, le=1.0)
    combined_score: float = Field(ge=0.0, le=1.0)
    grounded: bool
    most_similar_source: str


class GroundingResult(BaseModel):
    overall_score: float = Field(ge=0.0, le=1.0)
    grounded_ratio: float = Field(ge=0.0, le=1.0)
    sentence_scores: list[SentenceScore]
    flagged_claims: list[SentenceScore]
    metadata: ReportMetadata
