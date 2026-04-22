import asyncio
import time
import anthropic
from agents.judge_a import JudgeAAgent
from agents.judge_b import JudgeBAgent
from models.input import ProblemInput
from models.output import EvaluationReport, ConsolidatedAnalysis, JudgeOutput
from config import JUDGE_TIMEOUT


class Orchestrator:
    def __init__(self):
        client = anthropic.AsyncAnthropic()
        self.judge_a = JudgeAAgent(client)
        self.judge_b = JudgeBAgent(client)

    async def run(self, problem: ProblemInput) -> EvaluationReport:
        start = time.monotonic()

        results = await asyncio.gather(
            self._run_with_timeout(self.judge_a, problem),
            self._run_with_timeout(self.judge_b, problem),
            return_exceptions=True,
        )

        judge_a_out, judge_b_out = results
        if isinstance(judge_a_out, Exception):
            raise RuntimeError(f"Judge A 평가 실패: {judge_a_out}") from judge_a_out
        if isinstance(judge_b_out, Exception):
            raise RuntimeError(f"Judge B 평가 실패: {judge_b_out}") from judge_b_out

        consolidated = self._consolidate(judge_a_out, judge_b_out)

        return EvaluationReport(
            problem_summary=problem.problem[:200] + ("..." if len(problem.problem) > 200 else ""),
            judge_a=judge_a_out,
            judge_b=judge_b_out,
            consolidated=consolidated,
            elapsed_seconds=time.monotonic() - start,
        )

    async def _run_with_timeout(self, agent, problem: ProblemInput, timeout: int = JUDGE_TIMEOUT):
        try:
            return await asyncio.wait_for(agent.evaluate(problem), timeout=timeout)
        except asyncio.TimeoutError:
            raise RuntimeError(f"{agent.judge_id} 응답 시간 초과 ({timeout}초)")

    def _consolidate(self, a: JudgeOutput, b: JudgeOutput) -> ConsolidatedAnalysis:
        gap = abs(b.difficulty.score - a.difficulty.score)
        return ConsolidatedAnalysis(
            score_gap=gap,
            gap_interpretation=self._interpret_gap(gap, a.difficulty.score, b.difficulty.score),
            recommended_target=self._recommend_target(a, b),
            common_suggestions=self._find_common(a, b),
            problem_quality_notes=self._quality_notes(a, b),
        )

    def _interpret_gap(self, gap: int, score_a: int, score_b: int) -> str:
        if gap == 0:
            return "두 에이전트의 난이도 평가가 일치합니다. 균형 잡힌 문제입니다."
        if gap == 1:
            return f"난이도 차이가 1단계로 양쪽 수준 모두에 적절한 문제입니다."
        if gap == 2:
            return f"난이도 차이가 2단계입니다. 특정 수준에 다소 편향된 문제일 수 있습니다."
        return f"난이도 차이가 {gap}단계로 큽니다. 문제가 특정 수준에 강하게 편향되어 있습니다."

    def _recommend_target(self, a: JudgeOutput, b: JudgeOutput) -> str:
        avg = (a.difficulty.score + b.difficulty.score) / 2
        if avg <= 1.5:
            return "입문자 (ML 기초 학습 단계)"
        if avg <= 2.5:
            return "초급자 (1년차 ML 엔지니어)"
        if avg <= 3.5:
            return "중급자 (2~3년차 ML/DL 엔지니어)"
        if avg <= 4.5:
            return "고급자 (4~6년차 DL 엔지니어)"
        return "전문가 (연구자 또는 시니어 엔지니어)"

    def _find_common(self, a: JudgeOutput, b: JudgeOutput) -> list[str]:
        a_keywords = {s.suggestion[:20] for s in a.suggestions}
        b_keywords = {s.suggestion[:20] for s in b.suggestions}
        common = a_keywords & b_keywords
        if common:
            return list(common)
        return ["두 에이전트 공통 제안: 문제 조건을 더 명확히 명시할 것을 권장합니다."]

    def _quality_notes(self, a: JudgeOutput, b: JudgeOutput) -> str:
        gap = abs(b.difficulty.score - a.difficulty.score)
        notes = []
        if gap >= 3:
            notes.append("난이도 편차가 커 특정 수준 응시자에게 부적합할 수 있습니다.")
        if a.difficulty.self_assessment == "도전적" and b.difficulty.self_assessment == "쉬움":
            notes.append("주니어에겐 어렵고 시니어에겐 쉬운 문제입니다. 중급자용으로 적합합니다.")
        if not notes:
            notes.append("전반적으로 균형 잡힌 문제입니다.")
        return " ".join(notes)
