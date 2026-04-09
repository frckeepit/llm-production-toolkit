"""Quickstart example — demonstrates all modules in sequence."""

from llm_production_toolkit.compliance import ComplianceMapper
from llm_production_toolkit.readiness import ReadinessAssessor


def main():
    # 1. Run a readiness assessment (non-interactive)
    print("=" * 60)
    print("Step 1: Production Readiness Assessment")
    print("=" * 60)

    assessor = ReadinessAssessor()
    # Example: a partially-ready deployment
    answers = {
        "mon-01": 2, "mon-02": 2, "mon-03": 1, "mon-04": 2,  # monitoring: decent
        "fb-01": 1, "fb-02": 0, "fb-03": 1,                   # fallback: weak
        "cs-01": 2, "cs-02": 1, "cs-03": 0,                   # content safety: partial
        "rl-01": 2, "rl-02": 1, "rl-03": 0,                   # rate limiting: partial
        "exp-01": 0, "exp-02": 0, "exp-03": 1,                 # experimentation: weak
        "fc-01": 2, "fc-02": 0, "fc-03": 0,                   # feedback: started
        "be-01": 0, "be-02": 0, "be-03": 0,                   # bias eval: not done
        "ls-01": 1, "ls-02": 0, "ls-03": 1,                   # latency: partial
        "dp-01": 2, "dp-02": 1, "dp-03": 1,                   # data privacy: decent
    }
    readiness_report = assessor.assess_from_answers(answers)
    print(assessor.generate_report(readiness_report))

    # 2. Map readiness results to compliance requirements
    print("\n" + "=" * 60)
    print("Step 2: Compliance Mapping")
    print("=" * 60)

    mapper = ComplianceMapper()
    compliance_report = mapper.map(readiness_report=readiness_report)
    print(mapper.generate_report(compliance_report))


if __name__ == "__main__":
    main()
