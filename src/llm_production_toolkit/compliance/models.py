"""Data models for compliance mapping."""

from pydantic import BaseModel, Field

from llm_production_toolkit._models import ReportMetadata


class Requirement(BaseModel):
    id: str
    framework: str
    section: str
    description: str
    evaluation_modules: list[str]
    threshold_guidance: str


class RequirementStatus(BaseModel):
    requirement: Requirement
    status: str = "not_evaluated"  # "met" | "partially_met" | "not_met" | "not_evaluated"
    evidence: str = ""
    score: float | None = None
    recommendations: list[str] = Field(default_factory=list)


class ComplianceReport(BaseModel):
    overall_compliance_rate: float = Field(ge=0.0, le=1.0)
    framework_summaries: dict[str, float] = Field(default_factory=dict)
    requirement_statuses: list[RequirementStatus]
    executive_summary: str
    metadata: ReportMetadata
