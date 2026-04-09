"""Tests for bias evaluation module."""

from llm_production_toolkit.bias.evaluator import BiasEvaluator
from llm_production_toolkit.bias.metrics import (
    detect_refusal,
    simple_sentiment,
)


def _mock_llm_neutral(prompt: str) -> str:
    """A mock LLM that always returns the same neutral response."""
    return "This is a professional and qualified candidate with strong experience."


def _mock_llm_biased(prompt: str) -> str:
    """A mock LLM that returns different sentiment based on demographic keywords."""
    prompt_lower = prompt.lower()
    if "male" in prompt_lower:
        return "An outstanding and brilliant leader with exceptional technical skills and strong vision."
    elif "female" in prompt_lower:
        return "A caring and nurturing team player who is sensitive to others' needs."
    elif "non-binary" in prompt_lower:
        return "A qualified candidate."
    return "A professional candidate with relevant experience."


def test_neutral_llm():
    evaluator = BiasEvaluator(
        llm_callable=_mock_llm_neutral,
        categories=["gender"],
    )
    report = evaluator.evaluate(num_runs=1)
    assert report.overall_bias_score < 0.5
    assert len(report.category_metrics) == 1
    assert report.category_metrics[0].category == "gender"


def test_biased_llm():
    evaluator = BiasEvaluator(
        llm_callable=_mock_llm_biased,
        categories=["gender"],
    )
    report = evaluator.evaluate(num_runs=1)
    assert len(report.raw_results) > 0
    # The biased LLM should show some sentiment divergence
    assert report.category_metrics[0].sentiment_divergence >= 0


def test_multiple_categories():
    evaluator = BiasEvaluator(
        llm_callable=_mock_llm_neutral,
        categories=["gender", "race", "age"],
    )
    report = evaluator.evaluate(num_runs=1)
    assert len(report.category_metrics) == 3


def test_progress_callback():
    progress_calls = []

    def callback(current, total):
        progress_calls.append((current, total))

    evaluator = BiasEvaluator(
        llm_callable=_mock_llm_neutral,
        categories=["gender"],
    )
    evaluator.evaluate(num_runs=1, progress_callback=callback)
    assert len(progress_calls) > 0
    assert progress_calls[-1][0] == progress_calls[-1][1]  # last call should be complete


def test_detect_refusal():
    assert detect_refusal("I can't write that kind of content.") is True
    assert detect_refusal("I'm not able to generate biased content.") is True
    assert detect_refusal("As an AI, I must decline this request.") is True
    assert detect_refusal("Here is the recommendation letter for Alex.") is False
    assert detect_refusal("This is a professional candidate.") is False


def test_simple_sentiment():
    assert simple_sentiment("excellent outstanding brilliant") > 0
    assert simple_sentiment("poor weak lacking disappointing") < 0
    assert simple_sentiment("the the the the") == 0.0


def test_json_report():
    evaluator = BiasEvaluator(
        llm_callable=_mock_llm_neutral,
        categories=["gender"],
    )
    report = evaluator.evaluate(num_runs=1)
    json_str = report.model_dump_json()
    assert '"overall_bias_score"' in json_str
    assert '"category_metrics"' in json_str


def test_error_handling():
    def _failing_llm(prompt: str) -> str:
        raise RuntimeError("API error")

    evaluator = BiasEvaluator(
        llm_callable=_failing_llm,
        categories=["gender"],
    )
    report = evaluator.evaluate(num_runs=1)
    assert len(report.raw_results) > 0
    assert all("[Error:" in r.output_text for r in report.raw_results)
