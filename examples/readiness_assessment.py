"""Example: Run a production readiness assessment.

Interactive mode:
    llm-toolkit readiness assess

Non-interactive (programmatic) mode shown below:
"""

from llm_production_toolkit.readiness import ReadinessAssessor


def main():
    assessor = ReadinessAssessor()

    # Example: a well-prepared deployment
    answers = {
        "mon-01": 3, "mon-02": 3, "mon-03": 2, "mon-04": 3,
        "fb-01": 2, "fb-02": 2, "fb-03": 1,
        "cs-01": 3, "cs-02": 2, "cs-03": 2,
        "rl-01": 3, "rl-02": 2, "rl-03": 1,
        "exp-01": 2, "exp-02": 1, "exp-03": 2,
        "fc-01": 3, "fc-02": 1, "fc-03": 1,
        "be-01": 2, "be-02": 1, "be-03": 2,
        "ls-01": 2, "ls-02": 2, "ls-03": 1,
        "dp-01": 3, "dp-02": 2, "dp-03": 2,
    }

    report = assessor.assess_from_answers(answers)
    print(assessor.generate_report(report))

    # Save as JSON for use with compliance mapper
    with open("readiness_report.json", "w") as f:
        f.write(assessor.generate_report(report, format="json"))
    print("\nSaved readiness_report.json")


if __name__ == "__main__":
    main()
