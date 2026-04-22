from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box
from models.output import EvaluationReport, JudgeOutput

console = Console()


def _stars(score: int) -> str:
    return "★" * score + "☆" * (5 - score)


def _render_judge_panel(judge: JudgeOutput) -> Panel:
    content = Text()

    content.append("\n[풀이]\n", style="bold cyan")
    content.append(judge.solution + "\n")

    content.append(f"\n[난이도] {_stars(judge.difficulty.score)} ({judge.difficulty.score}/5)\n", style="bold yellow")
    content.append(
        f"  개념: {judge.difficulty.concept_difficulty}  "
        f"구현: {judge.difficulty.implementation_difficulty}  "
        f"수학: {judge.difficulty.math_difficulty}\n"
    )
    content.append(f"  근거: {judge.difficulty.rationale}\n")
    content.append(f"  자가 평가: {judge.difficulty.self_assessment}\n")

    content.append("\n[개선 제안]\n", style="bold green")
    for i, s in enumerate(judge.suggestions, 1):
        content.append(f"  {i}. {s.suggestion}\n")
        content.append(f"     → 기대 효과: {s.expected_effect}\n", style="dim")
        content.append(f"     변형 예시: {s.revised_example}\n", style="italic")

    title = f"[bold]{judge.judge_id.upper()}[/bold] │ {judge.persona_label}"
    return Panel(content, title=title, border_style="blue", box=box.ROUNDED)


def render_report(report: EvaluationReport) -> None:
    console.print()
    console.print(
        Panel(
            f"[bold]문제 요약:[/bold] {report.problem_summary}",
            title="[bold white]AI 문제 평가 리포트[/bold white]",
            border_style="white",
            box=box.DOUBLE,
        )
    )

    console.print(_render_judge_panel(report.judge_a))
    console.print(_render_judge_panel(report.judge_b))

    table = Table(box=box.ROUNDED, border_style="magenta", show_header=False)
    table.add_column("항목", style="bold")
    table.add_column("내용")
    table.add_row(
        "난이도 점수 차이",
        f"{report.consolidated.score_gap}점 "
        f"(Judge A: {report.judge_a.difficulty.score}점 / Judge B: {report.judge_b.difficulty.score}점)",
    )
    table.add_row("해석", report.consolidated.gap_interpretation)
    table.add_row("권장 대상", report.consolidated.recommended_target)
    table.add_row("공통 개선 방향", "\n".join(f"· {s}" for s in report.consolidated.common_suggestions))
    table.add_row("품질 노트", report.consolidated.problem_quality_notes)
    table.add_row("처리 시간", f"{report.elapsed_seconds:.1f}초")

    console.print(Panel(table, title="[bold magenta]종합 분석[/bold magenta]", border_style="magenta", box=box.ROUNDED))
    console.print()
