"""Shared utilities — lazy imports and model caching."""

from __future__ import annotations

import functools
import re
from pathlib import Path


def get_cache_dir() -> Path:
    """Return ~/.cache/llm_production_toolkit, creating if needed."""
    cache = Path.home() / ".cache" / "llm_production_toolkit"
    cache.mkdir(parents=True, exist_ok=True)
    return cache


@functools.lru_cache(maxsize=4)
def load_sentence_model(model_name: str = "all-MiniLM-L6-v2"):
    """Load and cache a sentence-transformers model. Downloaded on first use."""
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        raise ImportError(
            "sentence-transformers is required. "
            "Install with: pip install llm-production-toolkit[hallucination]"
        )
    return SentenceTransformer(model_name, cache_folder=str(get_cache_dir()))


@functools.lru_cache(maxsize=2)
def load_nli_model(model_name: str = "cross-encoder/nli-deberta-v3-small"):
    """Load and cache an NLI cross-encoder model."""
    try:
        from sentence_transformers import CrossEncoder
    except ImportError:
        raise ImportError(
            "sentence-transformers is required. "
            "Install with: pip install llm-production-toolkit[hallucination]"
        )
    return CrossEncoder(model_name)


def split_sentences(text: str) -> list[str]:
    """Split text into sentences. Uses nltk if available, regex fallback."""
    try:
        import nltk

        try:
            return nltk.sent_tokenize(text)
        except LookupError:
            nltk.download("punkt_tab", quiet=True)
            return nltk.sent_tokenize(text)
    except ImportError:
        pass

    # Regex fallback: split on sentence-ending punctuation followed by space + capital
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip())
    return [p.strip() for p in parts if p.strip()]
