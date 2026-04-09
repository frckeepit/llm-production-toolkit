"""Tests for compliance mapping module."""

from llm_production_toolkit.compliance.frameworks import REQUIREMENTS
from llm_production_toolkit.compliance.mapper import ComplianceMapper
from llm_production_toolkit.readiness.assessor import ReadinessAssessor
from llm_production_toolkit.readiness.checklist import CATEGORIES


def _make_readiness_report(score_value: int = 2):
    """Helper to create a readiness report with uniform scores."""
    assessor = ReadinessAssessor()
    ids = []
    for items in CATEGORIES.values():
        for item in items:
            ids.append(item.id)
    answers = {id: score_value for id in ids}
    return assessor.assess_from_answers(answers)


def test_no_inputs():
    mapper = ComplianceMapper()
    report = mapper.map()
    assert report.overall_compliance_rate == 0.0
    assert all(s.status == "not_evaluated" for s in report.requirement_statuses)


def test_readiness_only():
    mapper = ComplianceMapper()
    readiness = _make_readiness_report(3)
    report = mapper.map(readiness_report=readiness)
    evaluated = [s for s in report.requirement_statuses if s.status != "not_evaluated"]
    assert len(evaluated) > 0
    assert report.overall_compliance_rate > 0


def test_low_readiness():
    mapper = ComplianceMapper()
    readiness = _make_readiness_report(0)
    report = mapper.map(readiness_report=readiness)
    met = [s for s in report.requirement_statuses if s.status == "met"]
    assert len(met) == 0


def test_framework_summaries():
    mapper = ComplianceMapper()
    readiness = _make_readiness_report(3)
    report = mapper.map(readiness_report=readiness)
    assert len(report.framework_summaries) > 0
    for fw, rate in report.framework_summaries.items():
        assert 0.0 <= rate <= 1.0


def test_executive_summary_not_empty():
    mapper = ComplianceMapper()
    readiness = _make_readiness_report(2)
    report = mapper.map(readiness_report=readiness)
    assert len(report.executive_summary) > 0


def test_json_report():
    mapper = ComplianceMapper()
    readiness = _make_readiness_report(2)
    report = mapper.map(readiness_report=readiness)
    json_str = mapper.generate_report(report, format="json")
    assert '"overall_compliance_rate"' in json_str


def test_markdown_report():
    mapper = ComplianceMapper()
    readiness = _make_readiness_report(2)
    report = mapper.map(readiness_report=readiness)
    md = mapper.generate_report(report, format="markdown")
    assert "# AI Compliance Report" in md
    assert "Framework Summary" in md


def test_requirement_count():
    assert len(REQUIREMENTS) >= 14
