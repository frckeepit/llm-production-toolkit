"""Example: Check if LLM output is grounded in source documents.

Requires: pip install llm-production-toolkit[hallucination]
"""

from llm_production_toolkit.hallucination.evaluator import GroundingEvaluator


def main():
    evaluator = GroundingEvaluator()

    source = (
        "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris, France. "
        "It was constructed from 1887 to 1889 as the centerpiece of the 1889 World's Fair. "
        "The tower is 330 metres tall."
    )

    # Test with a grounded output
    print("=== Grounded Output ===")
    result = evaluator.evaluate(
        llm_output="The Eiffel Tower is in Paris and was built for the 1889 World's Fair.",
        source_context=source,
    )
    print(f"Overall score: {result.overall_score:.2f}")
    print(f"Grounded ratio: {result.grounded_ratio:.0%}")
    for s in result.sentence_scores:
        status = "GROUNDED" if s.grounded else "UNGROUNDED"
        print(f"  [{status}] {s.sentence} (score: {s.combined_score:.2f})")

    # Test with a hallucinated output
    print("\n=== Hallucinated Output ===")
    result = evaluator.evaluate(
        llm_output="The Eiffel Tower is in Berlin. It was built in 1820 by Napoleon.",
        source_context=source,
    )
    print(f"Overall score: {result.overall_score:.2f}")
    print(f"Grounded ratio: {result.grounded_ratio:.0%}")
    print(f"Flagged claims: {len(result.flagged_claims)}")
    for s in result.flagged_claims:
        print(f"  [FLAGGED] {s.sentence} (score: {s.combined_score:.2f})")


if __name__ == "__main__":
    main()
