#!/usr/bin/env python3
"""AI 문제 평가 멀티 에이전트 시스템 — CLI 진입점"""
import asyncio
import argparse
import sys

from models.input import ProblemInput
from agents.orchestrator import Orchestrator
from report.renderer import render_report, console
from config import MIN_PROBLEM_LENGTH, MAX_PROBLEM_LENGTH


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AI/ML 문제를 두 심사위원 에이전트가 평가합니다.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--file", "-f", help="문제가 담긴 텍스트 파일 경로")
    parser.add_argument(
        "--domain",
        choices=["NLP", "CV", "RL", "ML_general", "DL_general", "auto"],
        default="auto",
        help="문제 도메인 힌트 (기본값: auto)",
    )
    parser.add_argument(
        "--type",
        dest="problem_type",
        choices=["concept", "code", "math", "design", "auto"],
        default="auto",
        help="문제 유형 힌트 (기본값: auto)",
    )
    parser.add_argument("--context", help="문제 출제 배경 (면접용, 시험용 등)")
    return parser


def read_problem_from_file(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    except FileNotFoundError:
        console.print(f"[red]파일을 찾을 수 없습니다: {path}[/red]")
        sys.exit(1)
    except OSError as e:
        console.print(f"[red]파일 읽기 오류: {e}[/red]")
        sys.exit(1)


def read_problem_interactive() -> str:
    console.print("[bold cyan]AI 문제 평가 시스템[/bold cyan]")
    console.print("평가할 AI/ML 문제를 입력하세요.")
    console.print(f"  (최소 {MIN_PROBLEM_LENGTH}자 / 최대 {MAX_PROBLEM_LENGTH}자)")
    console.print("  입력을 마치려면 빈 줄에서 Ctrl+D (Mac/Linux) 또는 Ctrl+Z (Windows)를 누르세요.\n")

    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass

    return "\n".join(lines).strip()


def validate_problem(text: str) -> str:
    if len(text) < MIN_PROBLEM_LENGTH:
        console.print(f"[red]문제가 너무 짧습니다. 최소 {MIN_PROBLEM_LENGTH}자 이상 입력해주세요.[/red]")
        sys.exit(1)
    if len(text) > MAX_PROBLEM_LENGTH:
        console.print(f"[yellow]문제가 {MAX_PROBLEM_LENGTH}자를 초과하여 잘립니다.[/yellow]")
        text = text[:MAX_PROBLEM_LENGTH]
    return text


async def main_async() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.file:
        raw_problem = read_problem_from_file(args.file)
    else:
        raw_problem = read_problem_interactive()

    problem_text = validate_problem(raw_problem)

    problem = ProblemInput(
        problem=problem_text,
        domain=args.domain,
        problem_type=args.problem_type,
        context=args.context,
    )

    console.print("\n[bold]두 심사위원 에이전트가 병렬로 문제를 평가 중입니다...[/bold]")

    try:
        orchestrator = Orchestrator()
        report = await orchestrator.run(problem)
        render_report(report)
    except RuntimeError as e:
        console.print(f"[red]평가 실패: {e}[/red]")
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n[yellow]사용자에 의해 중단되었습니다.[/yellow]")
        sys.exit(0)


def main() -> None:
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
