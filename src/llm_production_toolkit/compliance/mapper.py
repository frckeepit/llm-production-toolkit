"""Core compliance mapping engine."""

from __future__ import annotations

from llm_production_toolkit._models import ReportMetadata
from llm_production_toolkit.compliance.frameworks import REQUIREMENTS
from llm_production_toolkit.compliance.models import (
    ComplianceReport,
    Requirement,
    RequirementStatus,
)


class ComplianceMapper:
    def __init__(self, requirements: list[Requirement] | None = None):
        self.requirements = requirements or REQUIREMENTS

    def map(
        self,
        hallucination_result=None,
        bias_report=None,
        readiness_report=None,
    ) -> ComplianceReport:
        available_modules: set[str] = set()
        if hallucination_result is not None:
            available_modules.add("hallucination")
        if bias_report is not None:
            available_modules.add("bias")
        if readiness_report is not None:
            available_modules.add("readiness")

        # Build readiness category lookup
        readiness_pcts: dict[str, float] = {}
        if readiness_report is not None:
            for cs in readiness_report.category_scores:
                readiness_pcts[cs.category] = cs.percentage

        statuses: list[RequirementStatus] = []
        for req in self.requirements:
            needed = set(req.evaluation_modules)
            if not needed.intersection(available_modules):
                statuses.append(RequirementStatus(
                    requirement=req,
                    status="not_evaluated",
                    evidence="Required module(s) not provided: " + ", ".join(needed),
                ))
                continue

            status, score, evidence, recs = self._evaluate_requirement(
                req, hallucination_result, bias_report, readiness_pcts, available_modules
            )
            statuses.append(RequirementStatus(
                requirement=req,
                status=status,
                score=score,
                evidence=evidence,
                recommendations=recs,
            ))

        met = sum(1 for s in statuses if s.status == "met")
        evaluated = sum(1 for s in statuses if s.status != "not_evaluated")
        rate = met / evaluated if evaluated > 0 else 0.0

        fw_summaries = self._framework_summaries(statuses)
        summary = self._executive_summary(rate, fw_summaries, statuses)

        return ComplianceReport(
            overall_compliance_rate=round(rate, 3),
            framework_summaries=fw_summaries,
            requirement_statuses=statuses,
            executive_summary=summary,
            metadata=ReportMetadata(module="compliance"),
        )

    def _evaluate_requirement(
        self, req, hallucination_result, bias_report, readiness_pcts, available_modules
    ) -> tuple[str, float | None, str, list[str]]:
        scores: list[float] = []
        evidence_parts: list[str] = []
        recs: list[str] = []

        if "hallucination" in req.evaluation_modules and hallucination_result is not None:
            gs = hallucination_result.overall_score
            gr = hallucination_result.grounded_ratio
            scores.append(gs)
            evidence_parts.append(f"Grounding score: {gs:.2f}, grounded ratio: {gr:.0%}")
            if gs < 0.7:
                recs.append("Improve grounding — score below 0.7 threshold")
            if gr < 0.8:
                recs.append(f"Reduce ungrounded claims — currently {1-gr:.0%} ungrounded")

        if "bias" in req.evaluation_modules and bias_report is not None:
            bs = bias_report.overall_bias_score
            scores.append(1.0 - bs)  # invert: lower bias = higher compliance
            evidence_parts.append(f"Bias score: {bs:.2f}")
            if bs > 0.3:
                recs.append("Reduce bias — score above 0.3 threshold")

        if "readiness" in req.evaluation_modules and "readiness" in available_modules:
            relevant_cats = self._relevant_readiness_categories(req)
            cat_scores = []
            for cat in relevant_cats:
                if cat in readiness_pcts:
                    cat_scores.append(readiness_pcts[cat])
                    evidence_parts.append(f"Readiness {cat}: {readiness_pcts[cat]:.0f}%")
            if cat_scores:
                avg = sum(cat_scores) / len(cat_scores)
                scores.append(avg / 100.0)
                if avg < 60:
                    recs.append(f"Improve readiness in: {', '.join(relevant_cats)}")

        if "feedback" in req.evaluation_modules and "readiness" in available_modules:
            fc = readiness_pcts.get("feedback_collection", 0)
            scores.append(fc / 100.0)
            evidence_parts.append(f"Feedback collection readiness: {fc:.0f}%")

        if not scores:
            return "not_evaluated", None, "Insufficient data", []

        avg_score = sum(scores) / len(scores)
        if avg_score >= 0.6:
            status = "met"
        elif avg_score >= 0.4:
            status = "partially_met"
        else:
            status = "not_met"

        return status, round(avg_score, 3), "; ".join(evidence_parts), recs

    def _relevant_readiness_categories(self, req: Requirement) -> list[str]:
        mapping = {
            "RM-01": ["content_safety"],
            "RM-02": ["monitoring"],
            "RM-03": ["fallback"],
            "OQ-02": ["content_safety"],
            "OQ-03": ["feedback_collection"],
            "FB-02": ["bias_evaluation"],
            "FB-03": ["bias_evaluation"],
            "SEC-01": ["content_safety"],
            "SEC-02": ["data_privacy"],
            "OP-01": ["latency_sla"],
            "OP-02": ["rate_limiting"],
            "OP-03": ["experimentation"],
            "OP-04": ["data_privacy"],
        }
        return mapping.get(req.id, [])

    def _framework_summaries(self, statuses: list[RequirementStatus]) -> dict[str, float]:
        fw_met: dict[str, int] = {}
        fw_total: dict[str, int] = {}
        for s in statuses:
            fw = s.requirement.framework
            if s.status == "not_evaluated":
                continue
            fw_total[fw] = fw_total.get(fw, 0) + 1
            if s.status == "met":
                fw_met[fw] = fw_met.get(fw, 0) + 1
        return {
            fw: round(fw_met.get(fw, 0) / total, 3) if total > 0 else 0.0
            for fw, total in fw_total.items()
        }

    def _executive_summary(
        self, rate: float, fw_summaries: dict[str, float], statuses: list[RequirementStatus]
    ) -> str:
        evaluated = sum(1 for s in statuses if s.status != "not_evaluated")
        met = sum(1 for s in statuses if s.status == "met")
        partial = sum(1 for s in statuses if s.status == "partially_met")
        not_met = sum(1 for s in statuses if s.status == "not_met")
        not_eval = sum(1 for s in statuses if s.status == "not_evaluated")

        lines = [
            f"Evaluated {evaluated} of {len(statuses)} requirements.",
            f"Met: {met}, Partially Met: {partial}, Not Met: {not_met}, Not Evaluated: {not_eval}.",
            f"Overall compliance rate: {rate:.0%}.",
        ]

        if rate >= 0.8:
            lines.append("Strong compliance posture. Address remaining gaps for full coverage.")
        elif rate >= 0.5:
            lines.append("Moderate compliance. Focus on 'not met' requirements first.")
        else:
            lines.append("Significant compliance gaps. Prioritize critical requirements.")

        return " ".join(lines)

    def generate_report(self, report: ComplianceReport, format: str = "markdown") -> str:
        if format == "json":
            return report.model_dump_json(indent=2)
        return self._render_markdown(report)

    def _render_markdown(self, report: ComplianceReport) -> str:
        lines: list[str] = []
        lines.append("# AI Compliance Report\n")
        lines.append(f"**Overall Compliance: {report.overall_compliance_rate:.0%}**\n")
        lines.append(f"{report.executive_summary}\n")

        lines.append("## Framework Summary\n")
        lines.append("| Framework | Compliance Rate |")
        lines.append("|-----------|----------------|")
        for fw, rate in report.framework_summaries.items():
            lines.append(f"| {fw} | {rate:.0%} |")

        lines.append("\n## Requirement Details\n")
        lines.append("| ID | Requirement | Status | Score |")
        lines.append("|----|-------------|--------|-------|")
        for s in report.requirement_statuses:
            icon = {"met": "OK", "partially_met": "~", "not_met": "X", "not_evaluated": "-"}
            score_str = f"{s.score:.2f}" if s.score is not None else "-"
            lines.append(
                f"| {s.requirement.id} | {s.requirement.description[:60]}... "
                f"| {icon.get(s.status, '?')} {s.status} | {score_str} |"
            )

        not_met = [s for s in report.requirement_statuses if s.status in ("not_met", "partially_met")]
        if not_met:
            lines.append("\n## Action Items\n")
            for s in not_met:
                lines.append(f"### {s.requirement.id}: {s.requirement.section}")
                lines.append(f"- **Status:** {s.status}")
                lines.append(f"- **Evidence:** {s.evidence}")
                for rec in s.recommendations:
                    lines.append(f"- **Action:** {rec}")
                lines.append("")

        lines.append(f"\n---\n*LLM Production Toolkit v{report.metadata.toolkit_version}*\n")
        return "\n".join(lines)
