"""Core readiness assessment engine."""

from __future__ import annotations

from llm_production_toolkit._models import ReportMetadata
from llm_production_toolkit.readiness.checklist import (
    CATEGORIES,
    CATEGORY_DISPLAY_NAMES,
    SCORE_LABELS,
)
from llm_production_toolkit.readiness.models import CategoryScore, ReadinessReport


def _compute_band(score: float) -> str:
    if score >= 85:
        return "Exemplary"
    elif score >= 65:
        return "Ready"
    elif score >= 40:
        return "Partially Ready"
    return "Not Ready"


def _generate_recommendations(category_scores: list[CategoryScore]) -> list[str]:
    recs: list[str] = []
    for cs in sorted(category_scores, key=lambda c: c.percentage):
        if cs.percentage >= 80:
            continue
        if cs.percentage < 30:
            recs.append(f"[Critical] {cs.display_name}: score {cs.percentage:.0f}% - needs immediate attention")
        elif cs.percentage < 60:
            recs.append(f"[High] {cs.display_name}: score {cs.percentage:.0f}% - significant gaps remain")
        else:
            recs.append(f"[Medium] {cs.display_name}: score {cs.percentage:.0f}% - close to ready, address remaining items")
    return recs


class ReadinessAssessor:
    def __init__(self, checklist: dict | None = None):
        self.checklist = checklist or CATEGORIES

    def assess_interactive(self) -> ReadinessReport:
        """Run interactive CLI assessment using Rich prompts."""
        from rich.console import Console
        from rich.panel import Panel
        from rich.prompt import IntPrompt

        console = Console()
        console.print(
            Panel(
                "[bold]LLM Production Readiness Assessment[/]\n\n"
                "Score each item from 0-3:\n"
                "  [dim]0 = Not started[/]\n"
                "  [yellow]1 = Partial[/]\n"
                "  [blue]2 = Implemented[/]\n"
                "  [green]3 = Verified[/]\n",
                title="Assessment",
            )
        )

        answers: dict[str, int] = {}
        for cat_key, items in self.checklist.items():
            display = CATEGORY_DISPLAY_NAMES.get(cat_key, cat_key)
            console.print(f"\n[bold underline]{display}[/]")
            for item in items:
                console.print(f"\n  [bold]{item.question}[/]")
                console.print(f"  [dim]{item.description}[/]")
                console.print(f"  [dim italic]Verified means: {item.guidance}[/]")
                score = IntPrompt.ask(
                    "  Score (0-3)",
                    choices=["0", "1", "2", "3"],
                    default=0,
                    console=console,
                )
                answers[item.id] = score
                label = SCORE_LABELS[score]
                color = ["red", "yellow", "blue", "green"][score]
                console.print(f"  [{color}]→ {label}[/]")

        return self.assess_from_answers(answers)

    def assess_from_answers(self, answers: dict[str, int]) -> ReadinessReport:
        """Non-interactive assessment from a dict of {item_id: score}."""
        category_scores: list[CategoryScore] = []
        total_weighted = 0.0
        total_max_weighted = 0.0

        for cat_key, items in self.checklist.items():
            display = CATEGORY_DISPLAY_NAMES.get(cat_key, cat_key)
            item_scores: list[tuple[str, int]] = []
            raw = 0.0
            max_raw = 0.0

            for item in items:
                score = answers.get(item.id, 0)
                score = max(0, min(3, score))
                item_scores.append((item.id, score))
                raw += score * item.weight
                max_raw += 3 * item.weight

            pct = (raw / max_raw * 100) if max_raw > 0 else 0
            category_scores.append(
                CategoryScore(
                    category=cat_key,
                    display_name=display,
                    items=item_scores,
                    raw_score=raw,
                    max_score=max_raw,
                    percentage=round(pct, 1),
                )
            )
            total_weighted += raw
            total_max_weighted += max_raw

        overall = (total_weighted / total_max_weighted * 100) if total_max_weighted > 0 else 0
        overall = round(overall, 1)
        band = _compute_band(overall)
        recommendations = _generate_recommendations(category_scores)

        return ReadinessReport(
            overall_score=overall,
            band=band,
            category_scores=category_scores,
            recommendations=recommendations,
            metadata=ReportMetadata(module="readiness"),
        )

    def generate_report(self, report: ReadinessReport, format: str = "markdown") -> str:
        if format == "json":
            return report.model_dump_json(indent=2)
        return self._render_markdown(report)

    def _render_markdown(self, report: ReadinessReport) -> str:
        lines: list[str] = []
        lines.append("# LLM Production Readiness Report\n")
        lines.append(f"**Overall Score: {report.overall_score:.0f}/100 - {report.band}**\n")
        lines.append(f"Generated: {report.metadata.generated_at.strftime('%Y-%m-%d %H:%M UTC')}\n")

        lines.append("## Category Scores\n")
        lines.append("| Category | Score | Status |")
        lines.append("|----------|-------|--------|")
        for cs in report.category_scores:
            bar = _progress_bar(cs.percentage)
            lines.append(f"| {cs.display_name} | {cs.percentage:.0f}% | {bar} |")

        if report.recommendations:
            lines.append("\n## Recommendations\n")
            for rec in report.recommendations:
                lines.append(f"- {rec}")

        lines.append(f"\n---\n*LLM Production Toolkit v{report.metadata.toolkit_version}*\n")
        return "\n".join(lines)


def _progress_bar(pct: float, width: int = 10) -> str:
    filled = int(pct / 100 * width)
    return "#" * filled + "-" * (width - filled)
