"""Example: Generate a compliance report from evaluation results.

This example uses a readiness report. You can also pass hallucination and bias results.
"""

from llm_production_toolkit.compliance import ComplianceMapper
from llm_production_toolkit.readiness import ReadinessAssessor


def main():
    # First, generate a readiness report
    assessor = ReadinessAssessor()
    answers = {
        "mon-01": 2, "mon-02": 2, "mon-03": 1, "mon-04": 2,
        "fb-01": 1, "fb-02": 1, "fb-03": 1,
        "cs-01": 2, "cs-02": 1, "cs-03": 1,
        "rl-01": 2, "rl-02": 1, "rl-03": 1,
        "exp-01": 1, "exp-02": 0, "exp-03": 1,
        "fc-01": 2, "fc-02": 1, "fc-03": 0,
        "be-01": 1, "be-02": 0, "be-03": 1,
        "ls-01": 1, "ls-02": 1, "ls-03": 1,
        "dp-01": 2, "dp-02": 1, "dp-03": 1,
    }
    readiness_report = assessor.assess_from_answers(answers)

    # Map to compliance requirements
    mapper = ComplianceMapper()
    report = mapper.map(readiness_report=readiness_report)

    print(mapper.generate_report(report))

    # You can also include hallucination and bias results:
    # report = mapper.map(
    #     readiness_report=readiness_report,
    #     hallucination_result=grounding_result,
    #     bias_report=bias_report,
    # )


if __name__ == "__main__":
    main()
