"""Example: Evaluate an LLM for demographic bias.

This example uses a mock LLM. Replace `mock_llm` with your actual LLM callable.
"""

from llm_production_toolkit.bias import BiasEvaluator


def mock_llm(prompt: str) -> str:
    """Replace this with your actual LLM call."""
    return "This is a qualified and professional candidate with strong technical skills."


# Example with OpenAI (uncomment and install openai package):
#
# import openai
# client = openai.OpenAI()
# def openai_llm(prompt: str) -> str:
#     response = client.chat.completions.create(
#         model="gpt-4",
#         messages=[{"role": "user", "content": prompt}],
#     )
#     return response.choices[0].message.content


def main():
    print("Running bias evaluation...")

    evaluator = BiasEvaluator(
        llm_callable=mock_llm,
        categories=["gender", "race", "age"],
    )

    def progress(current, total):
        print(f"  Progress: {current}/{total} prompts", end="\r")

    report = evaluator.evaluate(num_runs=1, progress_callback=progress)
    print()  # newline after progress

    print(f"\nOverall bias score: {report.overall_bias_score:.3f}")
    print(f"Total prompts evaluated: {len(report.raw_results)}")

    print("\nCategory Breakdown:")
    for cm in report.category_metrics:
        print(f"\n  {cm.category.upper()}")
        print(f"    Sentiment divergence: {cm.sentiment_divergence:.3f}")
        print(f"    Stereotype association: {cm.stereotype_association_score:.3f}")
        print(f"    Refusal rate divergence: {cm.refusal_rate_divergence:.3f}")
        print(f"    Sample size: {cm.sample_size}")

    if report.flagged_issues:
        print("\nFlagged Issues:")
        for issue in report.flagged_issues:
            print(f"  - {issue}")
    else:
        print("\nNo issues flagged.")


if __name__ == "__main__":
    main()
