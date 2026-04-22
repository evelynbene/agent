#!/usr/bin/env python3
"""데모 모드 — API 키 없이 전체 출력 흐름을 확인합니다."""
import time
import argparse
from models.output import (
    EvaluationReport,
    JudgeOutput,
    DifficultyAssessment,
    ImprovementSuggestion,
    ConsolidatedAnalysis,
)
from report.renderer import render_report, console


# ── Mock 1: Attention 구현 (중급) ─────────────────────────────────────────────
_REPORT_ATTENTION = EvaluationReport(
    problem_summary="Attention 메커니즘을 PyTorch로 구현하시오 (Multi-Head 포함).",
    judge_a=JudgeOutput(
        judge_id="judge_a",
        persona_label="1년차 ML 엔지니어",
        solution=(
            "PyTorch의 nn.MultiheadAttention을 활용하여 구현하겠습니다.\n\n"
            "```python\nimport torch\nimport torch.nn as nn\n\n"
            "class SimpleAttention(nn.Module):\n"
            "    def __init__(self, embed_dim, num_heads):\n"
            "        super().__init__()\n"
            "        self.attn = nn.MultiheadAttention(embed_dim, num_heads)\n\n"
            "    def forward(self, x):\n"
            "        return self.attn(x, x, x)\n```\n\n"
            "내부 수식(Q·K^T / √d_k) 유도는 이 부분은 제가 아직 공부가 필요합니다. "
            "라이브러리 API로 기능적으로 동작하는 수준으로 접근했습니다."
        ),
        difficulty=DifficultyAssessment(
            score=4, concept_difficulty="상", implementation_difficulty="상",
            math_difficulty="중",
            rationale="Attention 개념 이해 + Multi-Head 확장까지 요구하여 주니어에게는 도전적입니다.",
            self_assessment="도전적",
        ),
        suggestions=[
            ImprovementSuggestion(
                suggestion="라이브러리 API 사용만으로 제한",
                expected_effect="구현 부담 없이 개념 이해에 집중 가능",
                revised_example="nn.MultiheadAttention을 사용해 문장 분류 모델을 구현하시오.",
            ),
            ImprovementSuggestion(
                suggestion="단일 헤드(Single-Head)로 범위 축소",
                expected_effect="Multi-Head 복잡도 제거로 핵심 원리 학습",
                revised_example="Q, K, V가 주어질 때 Scaled Dot-Product Attention 출력을 계산하시오.",
            ),
        ],
        raw_response="[DEMO]",
    ),
    judge_b=JudgeOutput(
        judge_id="judge_b",
        persona_label="5년차 딥러닝 엔지니어",
        solution=(
            "Attention(Q,K,V) = softmax(QK^T / √d_k)V\n\n"
            "```python\nimport torch, math\nimport torch.nn.functional as F\n\n"
            "def sdpa(Q, K, V, mask=None):\n"
            "    d_k = Q.size(-1)\n"
            "    scores = torch.matmul(Q, K.transpose(-2,-1)) / math.sqrt(d_k)\n"
            "    if mask is not None: scores = scores.masked_fill(mask==0, -1e9)\n"
            "    return torch.matmul(F.softmax(scores, dim=-1), V)\n```\n\n"
            "실무 관점: Flash Attention(Dao et al., 2022)으로 O(N²) → O(N) 메모리 개선 가능. "
            "PyTorch 2.0+에서는 F.scaled_dot_product_attention()이 자동으로 Flash Attention 커널을 선택합니다."
        ),
        difficulty=DifficultyAssessment(
            score=2, concept_difficulty="중", implementation_difficulty="하",
            math_difficulty="중",
            rationale="시니어 관점에서 표준 코드로 30분 내 완성. 실무에서 이미 수십 번 구현한 패턴입니다.",
            self_assessment="쉬움",
        ),
        suggestions=[
            ImprovementSuggestion(
                suggestion="Flash Attention 구현으로 심화",
                expected_effect="메모리 효율 최적화 관점 학습",
                revised_example="Tiling 기법으로 O(N) 메모리 복잡도의 Attention을 구현하시오.",
            ),
            ImprovementSuggestion(
                suggestion="KV-Cache 적용",
                expected_effect="LLM 추론 최적화 실무 역량 강화",
                revised_example="Decoder Cross-Attention에 KV-Cache를 적용해 추론 속도를 개선하시오.",
            ),
        ],
        raw_response="[DEMO]",
    ),
    consolidated=ConsolidatedAnalysis(
        score_gap=2,
        gap_interpretation="주니어에게는 도전적이지만 시니어에게는 기본 수준입니다. 2~3년차 타겟에 적합합니다.",
        recommended_target="중급자 (2~3년차 ML/DL 엔지니어)",
        common_suggestions=["허용 라이브러리 범위 명시 필요", "수식 유도 포함 여부를 명확히 지정할 것"],
        problem_quality_notes="주니어에겐 어렵고 시니어에겐 쉬운 문제. 조건을 명확히 하면 더 좋은 문제가 됩니다.",
    ),
    elapsed_seconds=11.8,
)


# ── Mock 2: GRPO / RL 정책 최적화 (전문가급) ──────────────────────────────────
_REPORT_RL_EXPERT = EvaluationReport(
    problem_summary="GRPO가 기존 PPO와 구별되는 가장 결정적인 구조적 차이점은 무엇입니까?",
    judge_a=JudgeOutput(
        judge_id="judge_a",
        persona_label="1년차 ML 엔지니어",
        solution=(
            "PPO(Proximal Policy Optimization)는 강화학습 알고리즘으로, "
            "정책(policy)이 너무 크게 변하지 않도록 클리핑을 사용한다는 정도는 알고 있습니다.\n\n"
            "하지만 GRPO(Group Relative Policy Optimization)는 이 부분은 제가 아직 공부가 필요합니다. "
            "DeepSeek-R1 논문에서 처음 접했는데, '그룹 상대 보상'이라는 이름으로 보아 "
            "여러 샘플을 그룹으로 묶어 비교하는 방식인 것 같습니다. "
            "PPO처럼 별도 가치 함수(value function) 네트워크가 필요한지도 잘 모르겠습니다.\n\n"
            "정확한 수식이나 구조적 차이를 설명하기에는 제 현재 수준을 넘어서는 내용입니다."
        ),
        difficulty=DifficultyAssessment(
            score=5, concept_difficulty="상", implementation_difficulty="상",
            math_difficulty="상",
            rationale=(
                "GRPO는 2024년 말 DeepSeek-R1 논문에서 공개된 최신 알고리즘으로, "
                "강화학습 이론(policy gradient, advantage estimation)과 LLM 정렬(alignment) 모두를 "
                "깊게 이해해야 답할 수 있습니다. 1년차 수준에서는 사실상 답하기 어렵습니다."
            ),
            self_assessment="도전적",
        ),
        suggestions=[
            ImprovementSuggestion(
                suggestion="PPO 기본 개념만으로 범위 축소",
                expected_effect="주니어도 접근 가능한 수준으로 조정",
                revised_example="PPO에서 클리핑(clipping)이 필요한 이유와 수식을 설명하시오.",
            ),
            ImprovementSuggestion(
                suggestion="RLHF 전체 파이프라인 설명으로 대체",
                expected_effect="정책 최적화보다 넓은 개념에서 시작",
                revised_example="RLHF의 3단계(SFT → Reward Model → PPO)를 개념 수준으로 설명하시오.",
            ),
        ],
        raw_response="[DEMO]",
    ),
    judge_b=JudgeOutput(
        judge_id="judge_b",
        persona_label="5년차 딥러닝 엔지니어",
        solution=(
            "PPO와 GRPO의 가장 결정적인 구조적 차이는 **Critic(가치 함수) 네트워크의 제거**입니다.\n\n"
            "**PPO 구조:**\n"
            "- Actor(정책 네트워크) + Critic(가치 함수 네트워크) 두 모델 필요\n"
            "- Advantage = r + γV(s') - V(s) (Critic이 baseline 제공)\n"
            "- LLM 크기의 Critic 학습 비용이 그대로 추가됨\n\n"
            "**GRPO 구조 (DeepSeek-R1, Shao et al. 2024):**\n"
            "- Critic 완전 제거 → 같은 질문에서 G개 응답을 샘플링\n"
            "- Group 내 상대 보상으로 Advantage 추정:\n"
            "  A_i = (r_i - mean(r)) / std(r)   (i ∈ group)\n"
            "- Critic 없이도 안정적 학습 가능, 메모리·연산량 ~50% 절감\n\n"
            "**실무 관점:**\n"
            "LLM 스케일에서 Critic 네트워크는 Actor와 동일한 크기가 필요해 GPU 메모리를 2배 소모합니다. "
            "GRPO는 이를 그룹 내 통계로 대체하여 70B+ 모델 훈련을 현실적으로 만들었습니다. "
            "단, 그룹 샘플링 비용(G=8~16)이 발생하므로 배치 구성 전략이 중요합니다."
        ),
        difficulty=DifficultyAssessment(
            score=3, concept_difficulty="상", implementation_difficulty="중",
            math_difficulty="상",
            rationale=(
                "RL 이론(policy gradient, advantage estimation)과 최신 논문(DeepSeek-R1) 모두를 알아야 합니다. "
                "시니어 관점에서 개념 설명은 가능하지만, 실제 구현 및 하이퍼파라미터 튜닝은 "
                "실무 경험이 있어야 하므로 중간 난이도로 평가합니다."
            ),
            self_assessment="적정",
        ),
        suggestions=[
            ImprovementSuggestion(
                suggestion="GRPO loss 수식 유도 추가",
                expected_effect="알고리즘 이해를 구현 수준까지 심화",
                revised_example=(
                    "GRPO의 clipped surrogate loss를 PPO와 비교하여 수식으로 작성하고, "
                    "KL divergence 패널티 항의 역할을 설명하시오."
                ),
            ),
            ImprovementSuggestion(
                suggestion="실제 코드 구현 요구로 심화",
                expected_effect="이론-구현 연결 능력 검증",
                revised_example=(
                    "TRL 라이브러리를 사용하지 않고 GRPO의 그룹 advantage 계산 로직을 "
                    "PyTorch로 직접 구현하시오."
                ),
            ),
        ],
        raw_response="[DEMO]",
    ),
    consolidated=ConsolidatedAnalysis(
        score_gap=2,
        gap_interpretation=(
            "점수 차이 2점: 주니어는 사실상 답변 불가(5점)이고, 시니어에게는 설명 가능한 수준(3점)입니다. "
            "2024년 최신 논문 기반 문제로 시니어 중에서도 RL alignment 경험자에게 적합합니다."
        ),
        recommended_target="고급자 (RL alignment 경험 보유 5년차+)",
        common_suggestions=[
            "비교 대상(PPO)에 대한 사전 지식 수준을 명시할 것",
            "'구조적 차이'의 범위를 수식/코드/개념 중 어느 수준인지 명확히 할 것",
        ],
        problem_quality_notes=(
            "매우 시의성 높은 전문가급 문제입니다. "
            "주니어에게는 사실상 블라인드 스팟이며, "
            "RL alignment 실무 경험자를 선별하는 면접 문제로 적합합니다."
        ),
    ),
    elapsed_seconds=14.1,
)


# ── 키워드 기반 mock 선택기 ────────────────────────────────────────────────────
_RL_KEYWORDS = {"grpo", "ppo", "rlhf", "policy", "reward", "advantage", "deepseek", "alignment", "reinforce"}

def _select_mock(problem: str) -> EvaluationReport:
    lower = problem.lower()
    if any(kw in lower for kw in _RL_KEYWORDS):
        return _REPORT_RL_EXPERT
    return _REPORT_ATTENTION


def get_problem() -> str:
    parser = argparse.ArgumentParser(description="AI 문제 평가 데모 (API 키 불필요)")
    parser.add_argument("--problem", "-p", help="평가할 문제 텍스트")
    parser.add_argument("--file", "-f", help="문제가 담긴 텍스트 파일 경로")
    args = parser.parse_args()

    if args.file:
        with open(args.file, encoding="utf-8") as f:
            return f.read().strip()
    if args.problem:
        return args.problem

    console.print("[bold cyan]AI 문제 평가 데모[/bold cyan]")
    console.print("평가할 문제를 입력하세요. 입력 완료 후 빈 줄에서 Enter를 두 번 누르세요.")
    console.print("[dim](그냥 Enter를 누르면 기본 예제 문제로 실행됩니다)[/dim]\n")

    lines: list[str] = []
    try:
        while True:
            line = input()
            if line == "" and lines and lines[-1] == "":
                break
            lines.append(line)
    except EOFError:
        pass

    return "\n".join(lines).strip() or _REPORT_ATTENTION.problem_summary


def main():
    problem_text = get_problem()
    base_report = _select_mock(problem_text)
    report = base_report.model_copy(
        update={"problem_summary": problem_text[:200] + ("..." if len(problem_text) > 200 else "")}
    )

    console.print("\n[bold yellow][DEMO MODE] 실제 API 호출 없이 출력 형태를 확인합니다.[/bold yellow]")
    console.print(f"[dim]문제: {problem_text[:70]}{'...' if len(problem_text) > 70 else ''}[/dim]\n")

    time.sleep(0.5)
    console.print("[bold]두 심사위원 에이전트가 병렬로 문제를 평가 중입니다...[/bold]")
    time.sleep(1.0)

    render_report(report)


if __name__ == "__main__":
    main()
