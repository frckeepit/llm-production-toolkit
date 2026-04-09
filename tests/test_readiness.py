"""Tests for readiness assessment module."""

from llm_production_toolkit.readiness.assessor import ReadinessAssessor
from llm_production_toolkit.readiness.checklist import CATEGORIES


def _all_item_ids():
    ids = []
    for items in CATEGORIES.values():
        for item in items:
            ids.append(item.id)
    return ids


def test_all_zeros():
    assessor = ReadinessAssessor()
    answers = {id: 0 for id in _all_item_ids()}
    report = assessor.assess_from_answers(answers)
    assert report.overall_score == 0.0
    assert report.band == "Not Ready"
    assert len(report.recommendations) > 0


def test_all_threes():
    assessor = ReadinessAssessor()
    answers = {id: 3 for id in _all_item_ids()}
    report = assessor.assess_from_answers(answers)
    assert report.overall_score == 100.0
    assert report.band == "Exemplary"
    assert len(report.recommendations) == 0


def test_mixed_scores():
    assessor = ReadinessAssessor()
    ids = _all_item_ids()
    answers = {}
    for i, id in enumerate(ids):
        answers[id] = i % 4  # cycle through 0, 1, 2, 3
    report = assessor.assess_from_answers(answers)
    assert 0 < report.overall_score < 100
    assert report.band in ("Not Ready", "Partially Ready", "Ready", "Exemplary")


def test_missing_answers_default_to_zero():
    assessor = ReadinessAssessor()
    report = assessor.assess_from_answers({})
    assert report.overall_score == 0.0


def test_category_count():
    assessor = ReadinessAssessor()
    answers = {id: 1 for id in _all_item_ids()}
    report = assessor.assess_from_answers(answers)
    assert len(report.category_scores) == len(CATEGORIES)


def test_json_report():
    assessor = ReadinessAssessor()
    answers = {id: 2 for id in _all_item_ids()}
    report = assessor.assess_from_answers(answers)
    json_str = assessor.generate_report(report, format="json")
    assert '"overall_score"' in json_str
    assert '"band"' in json_str


def test_markdown_report():
    assessor = ReadinessAssessor()
    answers = {id: 2 for id in _all_item_ids()}
    report = assessor.assess_from_answers(answers)
    md = assessor.generate_report(report, format="markdown")
    assert "# LLM Production Readiness Report" in md
    assert "Category Scores" in md


def test_score_clamping():
    """Scores outside 0-3 are clamped."""
    assessor = ReadinessAssessor()
    ids = _all_item_ids()
    answers = {ids[0]: 5, ids[1]: -1}
    report = assessor.assess_from_answers(answers)
    assert report.overall_score >= 0
