"""Hallucination grounding evaluator."""

from llm_production_toolkit.hallucination.models import GroundingResult, SentenceScore

__all__ = ["GroundingResult", "SentenceScore"]


def GroundingEvaluator(*args, **kwargs):
    """Lazy import to avoid loading torch at import time."""
    from llm_production_toolkit.hallucination.evaluator import (
        GroundingEvaluator as _GroundingEvaluator,
    )

    return _GroundingEvaluator(*args, **kwargs)
