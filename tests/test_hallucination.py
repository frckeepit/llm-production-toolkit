"""Tests for hallucination grounding module."""

from unittest.mock import MagicMock

import numpy as np

from llm_production_toolkit.hallucination.models import GroundingResult, SentenceScore


class TestGroundingResult:
    def test_create_result(self):
        from llm_production_toolkit._models import ReportMetadata

        result = GroundingResult(
            overall_score=0.85,
            grounded_ratio=1.0,
            sentence_scores=[
                SentenceScore(
                    sentence="The tower is in Paris.",
                    similarity_score=0.9,
                    entailment_score=0.8,
                    combined_score=0.84,
                    grounded=True,
                    most_similar_source="The Eiffel Tower is in Paris, France.",
                )
            ],
            flagged_claims=[],
            metadata=ReportMetadata(module="hallucination"),
        )
        assert result.overall_score == 0.85
        assert result.grounded_ratio == 1.0
        assert len(result.flagged_claims) == 0

    def test_json_roundtrip(self):
        from llm_production_toolkit._models import ReportMetadata

        result = GroundingResult(
            overall_score=0.5,
            grounded_ratio=0.5,
            sentence_scores=[
                SentenceScore(
                    sentence="Test",
                    similarity_score=0.5,
                    entailment_score=0.5,
                    combined_score=0.5,
                    grounded=True,
                    most_similar_source="Test source",
                )
            ],
            flagged_claims=[],
            metadata=ReportMetadata(module="hallucination"),
        )
        json_str = result.model_dump_json()
        restored = GroundingResult.model_validate_json(json_str)
        assert restored.overall_score == result.overall_score


class TestGroundingEvaluator:
    """Tests using mocked models to avoid downloading real models."""

    def _make_evaluator(self):
        from llm_production_toolkit.hallucination.evaluator import GroundingEvaluator

        evaluator = GroundingEvaluator()

        # Mock the sentence model
        mock_sim = MagicMock()
        mock_sim.encode = MagicMock(side_effect=self._mock_encode)
        evaluator._sim_model = mock_sim

        # Mock the NLI model
        mock_nli = MagicMock()
        mock_nli.predict = MagicMock(side_effect=self._mock_nli_predict)
        evaluator._nli_model = mock_nli

        return evaluator

    def _mock_encode(self, sentences, **kwargs):
        """Return deterministic embeddings based on content."""
        embeddings = []
        for s in sentences:
            s_lower = s.lower()
            if "paris" in s_lower and "france" in s_lower:
                embeddings.append([0.9, 0.1, 0.0, 0.0])
            elif "paris" in s_lower:
                embeddings.append([0.8, 0.2, 0.0, 0.0])
            elif "berlin" in s_lower or "germany" in s_lower:
                embeddings.append([0.1, 0.9, 0.0, 0.0])
            elif "1887" in s_lower or "1889" in s_lower or "world" in s_lower:
                embeddings.append([0.0, 0.0, 0.9, 0.1])
            elif "1820" in s_lower or "napoleon" in s_lower:
                embeddings.append([0.0, 0.0, 0.1, 0.9])
            elif "eiffel" in s_lower:
                embeddings.append([0.7, 0.1, 0.1, 0.1])
            elif "330" in s_lower or "tall" in s_lower:
                embeddings.append([0.1, 0.0, 0.1, 0.8])
            else:
                embeddings.append([0.25, 0.25, 0.25, 0.25])
        return np.array(embeddings, dtype=np.float32)

    def _mock_nli_predict(self, pairs):
        """Return NLI scores: [contradiction, neutral, entailment]."""
        results = []
        for source, hypothesis in pairs:
            s_lower = source.lower()
            h_lower = hypothesis.lower()
            # If they talk about similar things, entailment
            if "paris" in s_lower and "paris" in h_lower:
                results.append([0.1, 0.1, 2.0])  # strong entailment
            elif "berlin" in h_lower and "paris" in s_lower:
                results.append([2.0, 0.1, 0.1])  # contradiction
            elif "1820" in h_lower and "1887" in s_lower:
                results.append([2.0, 0.1, 0.1])  # contradiction
            else:
                results.append([0.5, 1.0, 0.5])  # neutral
        return results

    def test_grounded_output(self, sample_source, sample_grounded_output):
        evaluator = self._make_evaluator()
        result = evaluator.evaluate(sample_grounded_output, sample_source)
        assert isinstance(result, GroundingResult)
        assert result.overall_score > 0.3
        assert result.grounded_ratio > 0

    def test_hallucinated_output(self, sample_source, sample_hallucinated_output):
        evaluator = self._make_evaluator()
        result = evaluator.evaluate(sample_hallucinated_output, sample_source)
        assert isinstance(result, GroundingResult)
        assert len(result.flagged_claims) > 0

    def test_empty_output(self, sample_source):
        evaluator = self._make_evaluator()
        result = evaluator.evaluate("", sample_source)
        assert result.overall_score == 1.0
        assert len(result.sentence_scores) == 0

    def test_no_source(self):
        evaluator = self._make_evaluator()
        result = evaluator.evaluate("Some claim about something.", "")
        assert result.overall_score == 0.0
        assert result.grounded_ratio == 0.0

    def test_multiple_sources(self, sample_source):
        evaluator = self._make_evaluator()
        sources = [sample_source, "Additional context about the tower."]
        result = evaluator.evaluate("The Eiffel Tower is in Paris.", sources)
        assert isinstance(result, GroundingResult)
        assert len(result.sentence_scores) >= 1
