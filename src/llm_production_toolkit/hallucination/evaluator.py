"""Core grounding evaluator — embedding similarity + NLI entailment."""

from __future__ import annotations

import numpy as np

from llm_production_toolkit._models import ReportMetadata
from llm_production_toolkit._utils import load_nli_model, load_sentence_model, split_sentences
from llm_production_toolkit.hallucination.models import GroundingResult, SentenceScore


class GroundingEvaluator:
    """Evaluate whether LLM output is grounded in source context.

    Uses two signals:
    1. Embedding cosine similarity — catches topical relevance
    2. NLI entailment — catches logical grounding

    The combined score is a weighted average of both signals.
    """

    def __init__(
        self,
        similarity_model: str = "all-MiniLM-L6-v2",
        nli_model: str = "cross-encoder/nli-deberta-v3-small",
        similarity_threshold: float = 0.5,
        entailment_threshold: float = 0.5,
        combined_weight_similarity: float = 0.4,
        combined_weight_entailment: float = 0.6,
    ):
        self.similarity_model_name = similarity_model
        self.nli_model_name = nli_model
        self.similarity_threshold = similarity_threshold
        self.entailment_threshold = entailment_threshold
        self.w_sim = combined_weight_similarity
        self.w_ent = combined_weight_entailment
        self._sim_model = None
        self._nli_model = None

    @property
    def sim_model(self):
        if self._sim_model is None:
            self._sim_model = load_sentence_model(self.similarity_model_name)
        return self._sim_model

    @property
    def nli_model(self):
        if self._nli_model is None:
            self._nli_model = load_nli_model(self.nli_model_name)
        return self._nli_model

    def evaluate(
        self,
        llm_output: str,
        source_context: str | list[str],
    ) -> GroundingResult:
        """Score how well llm_output is grounded in source_context."""
        output_sents = split_sentences(llm_output)
        if isinstance(source_context, str):
            source_sents = split_sentences(source_context)
        else:
            source_sents = []
            for ctx in source_context:
                source_sents.extend(split_sentences(ctx))

        if not output_sents:
            return self._empty_result()

        if not source_sents:
            return self._all_ungrounded(output_sents)

        # Encode all sentences
        output_embeddings = self.sim_model.encode(output_sents, convert_to_numpy=True)
        source_embeddings = self.sim_model.encode(source_sents, convert_to_numpy=True)

        # Compute cosine similarities
        # Normalize embeddings
        output_norm = output_embeddings / (
            np.linalg.norm(output_embeddings, axis=1, keepdims=True) + 1e-8
        )
        source_norm = source_embeddings / (
            np.linalg.norm(source_embeddings, axis=1, keepdims=True) + 1e-8
        )
        sim_matrix = output_norm @ source_norm.T  # (num_output, num_source)

        sentence_scores: list[SentenceScore] = []
        for i, out_sent in enumerate(output_sents):
            # Find best matching source sentence
            best_idx = int(np.argmax(sim_matrix[i]))
            sim_score = float(sim_matrix[i, best_idx])
            best_source = source_sents[best_idx]

            # NLI entailment check
            nli_scores = self.nli_model.predict([(best_source, out_sent)])
            # nli_scores shape: (1, 3) for [contradiction, neutral, entailment]
            ent_score = float(self._extract_entailment(nli_scores[0]))

            combined = self.w_sim * sim_score + self.w_ent * ent_score
            grounded = combined >= (
                self.w_sim * self.similarity_threshold
                + self.w_ent * self.entailment_threshold
            )

            sentence_scores.append(
                SentenceScore(
                    sentence=out_sent,
                    similarity_score=round(max(0.0, min(1.0, sim_score)), 4),
                    entailment_score=round(max(0.0, min(1.0, ent_score)), 4),
                    combined_score=round(max(0.0, min(1.0, combined)), 4),
                    grounded=grounded,
                    most_similar_source=best_source,
                )
            )

        grounded_count = sum(1 for s in sentence_scores if s.grounded)
        total = len(sentence_scores)
        overall = sum(s.combined_score for s in sentence_scores) / total
        flagged = [s for s in sentence_scores if not s.grounded]

        return GroundingResult(
            overall_score=round(overall, 4),
            grounded_ratio=round(grounded_count / total, 4),
            sentence_scores=sentence_scores,
            flagged_claims=flagged,
            metadata=ReportMetadata(module="hallucination"),
        )

    def _extract_entailment(self, nli_output) -> float:
        """Extract entailment probability from NLI model output.

        Different models return different formats:
        - 3-class: [contradiction, neutral, entailment]
        - Single score: scalar
        """
        if hasattr(nli_output, '__len__') and len(nli_output) == 3:
            # Softmax over 3 classes, return entailment probability
            scores = np.array(nli_output, dtype=float)
            exp_scores = np.exp(scores - np.max(scores))
            probs = exp_scores / exp_scores.sum()
            return float(probs[2])  # entailment class
        # Single score — already a probability
        return float(nli_output)

    def _empty_result(self) -> GroundingResult:
        return GroundingResult(
            overall_score=1.0,
            grounded_ratio=1.0,
            sentence_scores=[],
            flagged_claims=[],
            metadata=ReportMetadata(module="hallucination"),
        )

    def _all_ungrounded(self, sentences: list[str]) -> GroundingResult:
        scores = [
            SentenceScore(
                sentence=s,
                similarity_score=0.0,
                entailment_score=0.0,
                combined_score=0.0,
                grounded=False,
                most_similar_source="(no source provided)",
            )
            for s in sentences
        ]
        return GroundingResult(
            overall_score=0.0,
            grounded_ratio=0.0,
            sentence_scores=scores,
            flagged_claims=scores,
            metadata=ReportMetadata(module="hallucination"),
        )
