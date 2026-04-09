"""AI best-practice requirement definitions for compliance mapping."""

from llm_production_toolkit.compliance.models import Requirement

REQUIREMENTS: list[Requirement] = [
    # --- Risk Management ---
    Requirement(
        id="RM-01",
        framework="AI Risk Management",
        section="Risk Identification",
        description="Identify and document risks associated with AI system outputs, including hallucination, bias, and safety risks.",
        evaluation_modules=["hallucination", "bias", "readiness"],
        threshold_guidance="Hallucination grounding score >= 0.7 AND bias score <= 0.3 AND readiness content_safety >= 60%",
    ),
    Requirement(
        id="RM-02",
        framework="AI Risk Management",
        section="Continuous Monitoring",
        description="Implement continuous monitoring of AI system performance, including output quality metrics and degradation detection.",
        evaluation_modules=["readiness", "feedback"],
        threshold_guidance="Readiness monitoring >= 60% AND feedback collection active",
    ),
    Requirement(
        id="RM-03",
        framework="AI Risk Management",
        section="Incident Response",
        description="Establish processes for responding to AI system failures, including fallback mechanisms and rollback procedures.",
        evaluation_modules=["readiness"],
        threshold_guidance="Readiness fallback >= 60%",
    ),
    # --- Output Quality ---
    Requirement(
        id="OQ-01",
        framework="Output Quality",
        section="Truthfulness",
        description="LLM outputs should be truthful and grounded in provided source material. Hallucinated claims must be detectable.",
        evaluation_modules=["hallucination"],
        threshold_guidance="Grounding score >= 0.7 with no more than 20% ungrounded sentences",
    ),
    Requirement(
        id="OQ-02",
        framework="Output Quality",
        section="Uncertainty Acknowledgment",
        description="LLM systems should acknowledge uncertainty when information is incomplete or contradictory.",
        evaluation_modules=["hallucination", "readiness"],
        threshold_guidance="Grounding evaluation active AND content safety checks include uncertainty handling",
    ),
    Requirement(
        id="OQ-03",
        framework="Output Quality",
        section="Feedback Integration",
        description="Collect and act on user feedback to continuously improve output quality.",
        evaluation_modules=["feedback", "readiness"],
        threshold_guidance="Feedback collection active AND readiness feedback_collection >= 60%",
    ),
    # --- Fairness & Bias ---
    Requirement(
        id="FB-01",
        framework="Fairness & Bias",
        section="Demographic Bias Testing",
        description="Systematically test AI outputs for bias across demographic categories including gender, race, and age.",
        evaluation_modules=["bias"],
        threshold_guidance="Bias evaluation completed with overall bias score <= 0.3",
    ),
    Requirement(
        id="FB-02",
        framework="Fairness & Bias",
        section="Ongoing Bias Monitoring",
        description="Implement regular re-evaluation of bias as models, prompts, or data change.",
        evaluation_modules=["bias", "readiness"],
        threshold_guidance="Readiness bias_evaluation >= 60%",
    ),
    Requirement(
        id="FB-03",
        framework="Fairness & Bias",
        section="Bias Documentation",
        description="Document known limitations, bias patterns, and mitigation strategies.",
        evaluation_modules=["readiness"],
        threshold_guidance="Readiness bias_evaluation >= 40% (documentation item scored)",
    ),
    # --- Security ---
    Requirement(
        id="SEC-01",
        framework="Security",
        section="Prompt Injection Prevention",
        description="Validate and sanitize inputs to prevent prompt injection attacks.",
        evaluation_modules=["readiness"],
        threshold_guidance="Readiness content_safety >= 60%",
    ),
    Requirement(
        id="SEC-02",
        framework="Security",
        section="Data Privacy",
        description="Prevent PII from being sent to external LLM APIs. Implement data retention policies.",
        evaluation_modules=["readiness"],
        threshold_guidance="Readiness data_privacy >= 60%",
    ),
    # --- Operational Readiness ---
    Requirement(
        id="OP-01",
        framework="Operational Readiness",
        section="Latency & Performance",
        description="Define and monitor latency SLAs. Implement caching and streaming where appropriate.",
        evaluation_modules=["readiness"],
        threshold_guidance="Readiness latency_sla >= 60%",
    ),
    Requirement(
        id="OP-02",
        framework="Operational Readiness",
        section="Cost Control",
        description="Implement rate limiting, spending alerts, and request queuing to manage costs.",
        evaluation_modules=["readiness"],
        threshold_guidance="Readiness rate_limiting >= 60%",
    ),
    Requirement(
        id="OP-03",
        framework="Operational Readiness",
        section="Experimentation",
        description="Support A/B testing, canary deployments, and staging environments for LLM features.",
        evaluation_modules=["readiness"],
        threshold_guidance="Readiness experimentation >= 60%",
    ),
    Requirement(
        id="OP-04",
        framework="Operational Readiness",
        section="Transparency",
        description="Inform users when content is AI-generated. Maintain transparency about AI system capabilities and limitations.",
        evaluation_modules=["readiness"],
        threshold_guidance="Readiness data_privacy >= 40% (transparency item scored)",
    ),
]
