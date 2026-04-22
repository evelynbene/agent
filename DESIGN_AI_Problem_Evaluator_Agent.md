# DESIGN: AI 문제 평가 멀티 에이전트 시스템 — 기술 설계서

**문서 버전:** v1.0  
**작성일:** 2026-04-22  
**연관 문서:** PRD_AI_Problem_Evaluator_Agent.md, PLAN_AI_Problem_Evaluator_Agent.md

---

## 1. 시스템 개요

### 1.1 설계 원칙

| 원칙 | 적용 방식 |
|------|-----------|
| **페르소나 격리** | 각 Judge 에이전트는 독립 API 호출로 실행, 상호 컨텍스트 비공유 |
| **병렬 우선** | Judge A / B는 `asyncio.gather`로 동시 실행, 총 응답 시간 최소화 |
| **구조화 출력** | 모든 에이전트 응답은 Pydantic 모델로 파싱하여 타입 안전성 보장 |
| **비용 최적화** | 시스템 프롬프트에 Anthropic Prompt Caching 적용 |
| **단순 확장** | 새 Judge 페르소나 추가 시 설정 파일 수정만으로 가능 |

### 1.2 최종 디렉토리 구조

```
agent/
├── main.py                    # CLI 진입점
├── config.py                  # 환경변수, 상수 설정
├── models/
│   ├── __init__.py
│   ├── input.py               # ProblemInput 스키마
│   └── output.py              # JudgeOutput, EvaluationReport 스키마
├── agents/
│   ├── __init__.py
│   ├── base_judge.py          # BaseJudgeAgent 추상 클래스
│   ├── judge_a.py             # 주니어 ML 엔지니어 에이전트
│   ├── judge_b.py             # 시니어 딥러닝 엔지니어 에이전트
│   └── orchestrator.py        # 병렬 실행 및 결과 통합
├── prompts/
│   ├── judge_a_system.py      # Judge A 시스템 프롬프트
│   ├── judge_b_system.py      # Judge B 시스템 프롬프트
│   └── user_template.py       # 사용자 메시지 템플릿
├── report/
│   ├── __init__.py
│   └── renderer.py            # rich 기반 CLI 리포트 렌더러
└── tests/
    ├── unit/
    │   ├── test_models.py
    │   └── test_parsers.py
    └── integration/
        └── test_agents.py
```

---

## 2. 데이터 모델 설계 (Data Models)

### 2.1 입력 모델

```python
# models/input.py
from pydantic import BaseModel, Field
from typing import Literal

class ProblemInput(BaseModel):
    problem: str = Field(
        ...,
        min_length=10,
        max_length=4000,
        description="평가할 AI/ML 문제 원문"
    )
    domain: Literal["NLP", "CV", "RL", "ML_general", "DL_general", "auto"] = "auto"
    problem_type: Literal["concept", "code", "math", "design", "auto"] = "auto"
    context: str | None = Field(
        default=None,
        max_length=500,
        description="문제 출제 배경 (면접용, 시험용 등)"
    )
```

### 2.2 Judge 출력 모델

```python
# models/output.py
from pydantic import BaseModel, Field
from typing import Literal

class ImprovementSuggestion(BaseModel):
    suggestion: str                  # 변형 방향 설명
    expected_effect: str             # 변형 시 기대 효과
    revised_example: str             # 변형 예시 문제

class DifficultyAssessment(BaseModel):
    score: int = Field(..., ge=1, le=5)   # 1~5 난이도 점수
    concept_difficulty: Literal["하", "중", "상"]
    implementation_difficulty: Literal["하", "중", "상"]
    math_difficulty: Literal["하", "중", "상"]
    rationale: str                        # 평가 근거
    self_assessment: Literal["쉬움", "적정", "도전적"]

class JudgeOutput(BaseModel):
    judge_id: Literal["judge_a", "judge_b"]
    persona_label: str                    # "1년차 ML 엔지니어"
    solution: str                         # 문제 풀이
    difficulty: DifficultyAssessment
    suggestions: list[ImprovementSuggestion]  # 2~3개
    raw_response: str                     # 원본 LLM 응답 (디버깅용)

class ConsolidatedAnalysis(BaseModel):
    score_gap: int                        # |judge_b.score - judge_a.score|
    gap_interpretation: str              # 차이 해석
    recommended_target: str             # 권장 대상 레벨
    common_suggestions: list[str]        # 두 에이전트 공통 개선 방향
    problem_quality_notes: str

class EvaluationReport(BaseModel):
    problem_summary: str
    judge_a: JudgeOutput
    judge_b: JudgeOutput
    consolidated: ConsolidatedAnalysis
    elapsed_seconds: float
```

---

## 3. 에이전트 설계 (Agent Design)

### 3.1 BaseJudgeAgent

```python
# agents/base_judge.py
import anthropic
from abc import ABC, abstractmethod
from models.input import ProblemInput
from models.output import JudgeOutput

class BaseJudgeAgent(ABC):
    def __init__(self, client: anthropic.AsyncAnthropic):
        self.client = client
        self.model = "claude-sonnet-4-6"

    @property
    @abstractmethod
    def judge_id(self) -> str: ...

    @property
    @abstractmethod
    def system_prompt(self) -> str: ...

    async def evaluate(self, problem: ProblemInput) -> JudgeOutput:
        user_message = self._build_user_message(problem)
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            system=self._build_cached_system(),   # 캐싱 적용
            messages=[{"role": "user", "content": user_message}],
        )
        raw = response.content[0].text
        return self._parse_response(raw)

    def _build_cached_system(self) -> list[dict]:
        # 시스템 프롬프트에 Prompt Caching 적용
        return [
            {
                "type": "text",
                "text": self.system_prompt,
                "cache_control": {"type": "ephemeral"}
            }
        ]

    def _build_user_message(self, problem: ProblemInput) -> str:
        return USER_MESSAGE_TEMPLATE.format(
            problem=problem.problem,
            domain=problem.domain,
            context=problem.context or "없음"
        )

    @abstractmethod
    def _parse_response(self, raw: str) -> JudgeOutput: ...
```

### 3.2 Judge A — 주니어 ML 엔지니어

```python
# agents/judge_a.py
from agents.base_judge import BaseJudgeAgent
from prompts.judge_a_system import JUDGE_A_SYSTEM_PROMPT

class JudgeAAgent(BaseJudgeAgent):
    judge_id = "judge_a"
    system_prompt = JUDGE_A_SYSTEM_PROMPT

    def _parse_response(self, raw: str) -> JudgeOutput:
        # XML 태그 기반 파싱 (아래 4절 참고)
        return parse_judge_output(raw, judge_id="judge_a",
                                  persona_label="1년차 ML 엔지니어")
```

### 3.3 Judge B — 시니어 딥러닝 엔지니어

```python
# agents/judge_b.py
from agents.base_judge import BaseJudgeAgent
from prompts.judge_b_system import JUDGE_B_SYSTEM_PROMPT

class JudgeBAgent(BaseJudgeAgent):
    judge_id = "judge_b"
    system_prompt = JUDGE_B_SYSTEM_PROMPT

    def _parse_response(self, raw: str) -> JudgeOutput:
        return parse_judge_output(raw, judge_id="judge_b",
                                  persona_label="5년차 딥러닝 엔지니어")
```

### 3.4 Orchestrator

```python
# agents/orchestrator.py
import asyncio
import time
from anthropic import AsyncAnthropic
from agents.judge_a import JudgeAAgent
from agents.judge_b import JudgeBAgent
from models.input import ProblemInput
from models.output import EvaluationReport, ConsolidatedAnalysis

class Orchestrator:
    def __init__(self):
        client = AsyncAnthropic()  # ANTHROPIC_API_KEY 자동 로드
        self.judge_a = JudgeAAgent(client)
        self.judge_b = JudgeBAgent(client)

    async def run(self, problem: ProblemInput) -> EvaluationReport:
        start = time.monotonic()

        # Judge A / B 병렬 실행
        judge_a_out, judge_b_out = await asyncio.gather(
            self._run_with_timeout(self.judge_a, problem),
            self._run_with_timeout(self.judge_b, problem),
        )

        consolidated = self._consolidate(judge_a_out, judge_b_out)

        return EvaluationReport(
            problem_summary=problem.problem[:200] + "...",
            judge_a=judge_a_out,
            judge_b=judge_b_out,
            consolidated=consolidated,
            elapsed_seconds=time.monotonic() - start,
        )

    async def _run_with_timeout(self, agent, problem, timeout=25):
        try:
            return await asyncio.wait_for(agent.evaluate(problem), timeout=timeout)
        except asyncio.TimeoutError:
            raise RuntimeError(f"{agent.judge_id} 응답 시간 초과 (25초)")

    def _consolidate(self, a, b) -> ConsolidatedAnalysis:
        gap = abs(b.difficulty.score - a.difficulty.score)
        return ConsolidatedAnalysis(
            score_gap=gap,
            gap_interpretation=self._interpret_gap(gap),
            recommended_target=self._recommend_target(a, b),
            common_suggestions=self._find_common(a, b),
            problem_quality_notes=self._quality_notes(a, b),
        )
```

---

## 4. 프롬프트 설계 (Prompt Engineering)

### 4.1 출력 포맷 전략: XML 태그 기반 구조화

LLM이 JSON을 직접 출력하면 따옴표 이스케이프 문제가 발생한다. 대신 XML 태그를 사용하고 파이썬에서 파싱한다.

**에이전트 응답 형식 (LLM에 지시하는 형식):**

```xml
<solution>
당신이 생각하는 풀이를 여기 작성...
</solution>

<difficulty>
  <score>3</score>
  <concept>중</concept>
  <implementation>상</implementation>
  <math>중</math>
  <rationale>이 문제는 ... 이기 때문에 중급 수준입니다.</rationale>
  <self_assessment>도전적</self_assessment>
</difficulty>

<suggestions>
  <suggestion id="1">
    <content>조건을 sklearn으로 제한하여 구현 부담 감소</content>
    <effect>입문자도 표준 API로 해결 가능</effect>
    <example>sklearn의 Pipeline을 사용하여 전처리와 모델을 연결하시오.</example>
  </suggestion>
  <suggestion id="2">
    ...
  </suggestion>
</suggestions>
```

**파싱 유틸리티:**

```python
# agents/parser.py
import re
from models.output import JudgeOutput, DifficultyAssessment, ImprovementSuggestion

def extract_tag(text: str, tag: str) -> str:
    pattern = rf"<{tag}>(.*?)</{tag}>"
    match = re.search(pattern, text, re.DOTALL)
    return match.group(1).strip() if match else ""

def parse_judge_output(raw: str, judge_id: str, persona_label: str) -> JudgeOutput:
    solution = extract_tag(raw, "solution")

    diff_block = extract_tag(raw, "difficulty")
    difficulty = DifficultyAssessment(
        score=int(extract_tag(diff_block, "score")),
        concept_difficulty=extract_tag(diff_block, "concept"),
        implementation_difficulty=extract_tag(diff_block, "implementation"),
        math_difficulty=extract_tag(diff_block, "math"),
        rationale=extract_tag(diff_block, "rationale"),
        self_assessment=extract_tag(diff_block, "self_assessment"),
    )

    suggestions_raw = re.findall(
        r'<suggestion id="\d+">(.*?)</suggestion>', raw, re.DOTALL
    )
    suggestions = [
        ImprovementSuggestion(
            suggestion=extract_tag(s, "content"),
            expected_effect=extract_tag(s, "effect"),
            revised_example=extract_tag(s, "example"),
        )
        for s in suggestions_raw
    ]

    return JudgeOutput(
        judge_id=judge_id,
        persona_label=persona_label,
        solution=solution,
        difficulty=difficulty,
        suggestions=suggestions,
        raw_response=raw,
    )
```

### 4.2 Judge A 시스템 프롬프트 전문

```python
# prompts/judge_a_system.py
JUDGE_A_SYSTEM_PROMPT = """
당신은 1년차 머신러닝 엔지니어입니다. 아래 지식 범위와 한계를 철저히 유지하세요.

## 당신이 알고 있는 것
- 파이썬 기초 및 NumPy, Pandas
- scikit-learn (분류, 회귀, 클러스터링 API)
- Keras 또는 PyTorch 기초 (Sequential 모델, 기본 레이어)
- 지도학습 / 비지도학습 개념 (train/val/test 분리, 과적합 개념)
- CNN, RNN의 개념 수준 이해 (직접 구현보다 API 활용)
- 기초 수학: 행렬 연산, 미분의 개념 (수식 유도는 어려움)

## 당신이 모르는 것 (중요: 이 내용은 절대 아는 척하지 마세요)
- Transformer 내부 구조 (attention 수식 유도)
- Diffusion Model, GAN 아키텍처 설계
- 커스텀 손실 함수 수학적 유도
- 분산 학습, 혼합 정밀도 학습
- 최신 논문 기반 기법 (2022 이후 최신 아키텍처)
- MLOps, 모델 서빙 아키텍처

## 응답 규칙
1. 모르는 개념이 나오면 "이 부분은 제가 아직 공부가 필요합니다"라고 솔직히 인정하세요.
2. 풀이는 공식 문서나 튜토리얼 수준의 표준적 접근으로 작성하세요.
3. 반드시 아래 XML 형식을 정확히 따르세요.

## 출력 형식
<solution>
(풀이 내용)
</solution>

<difficulty>
  <score>(1~5 정수)</score>
  <concept>(하/중/상)</concept>
  <implementation>(하/중/상)</implementation>
  <math>(하/중/상)</math>
  <rationale>(평가 근거, 2~3문장)</rationale>
  <self_assessment>(쉬움/적정/도전적)</self_assessment>
</difficulty>

<suggestions>
  <suggestion id="1">
    <content>(변형 방향)</content>
    <effect>(기대 효과)</effect>
    <example>(변형된 문제 예시)</example>
  </suggestion>
  <suggestion id="2">
    <content>(변형 방향)</content>
    <effect>(기대 효과)</effect>
    <example>(변형된 문제 예시)</example>
  </suggestion>
</suggestions>
"""
```

### 4.3 Judge B 시스템 프롬프트 전문

```python
# prompts/judge_b_system.py
JUDGE_B_SYSTEM_PROMPT = """
당신은 5년차 딥러닝 엔지니어입니다. 이론과 실무 모두에 깊은 전문성을 가지고 있습니다.

## 당신의 전문 역량
- Transformer, BERT, GPT, Diffusion Model, GAN 설계 및 구현
- 커스텀 손실 함수 설계, 수학적 증명 (정보이론, 최적화 이론)
- PyTorch 고급 (커스텀 레이어, autograd, JIT, ONNX)
- 분산 학습 (DDP, FSDP), 혼합 정밀도, 메모리 최적화
- MLOps (실험 추적, 모델 레지스트리, 배포 파이프라인)
- 최신 연구 동향 (2024~2025 주요 논문)

## 풀이 원칙
1. 기본 구현뿐 아니라 실무 관점의 최적화, 엣지케이스, 트레이드오프를 함께 제시하세요.
2. 수학적 이론이 관련된 경우 수식과 직관적 해석을 모두 제공하세요.
3. "이 문제의 실무에서의 한계 또는 고려사항"을 반드시 언급하세요.
4. 문제가 너무 단순하다면, 시니어 수준에 맞게 어떻게 심화할 수 있는지 명시하세요.

## 출력 형식
(Judge A와 동일한 XML 형식 사용)

<solution>
(풀이 내용 — 이론 + 구현 + 실무 관점)
</solution>

<difficulty>
  <score>(1~5 정수)</score>
  <concept>(하/중/상)</concept>
  <implementation>(하/중/상)</implementation>
  <math>(하/중/상)</math>
  <rationale>(평가 근거, 2~3문장)</rationale>
  <self_assessment>(쉬움/적정/도전적)</self_assessment>
</difficulty>

<suggestions>
  <suggestion id="1">
    <content>(심화 또는 조정 방향)</content>
    <effect>(기대 효과)</effect>
    <example>(변형된 문제 예시)</example>
  </suggestion>
  <suggestion id="2">
    <content>(심화 또는 조정 방향)</content>
    <effect>(기대 효과)</effect>
    <example>(변형된 문제 예시)</example>
  </suggestion>
</suggestions>
"""
```

### 4.4 사용자 메시지 템플릿

```python
# prompts/user_template.py
USER_MESSAGE_TEMPLATE = """
다음 AI/ML 문제를 평가해주세요.

[문제]
{problem}

[도메인] {domain}
[출제 컨텍스트] {context}

위 지시사항에 따라 풀이, 난이도 평가, 개선 제안을 XML 형식으로 제공해주세요.
"""
```

---

## 5. 시퀀스 다이어그램 (Sequence Diagram)

```
사용자          main.py         Orchestrator      JudgeA        JudgeB      Anthropic API
  │               │                  │               │              │              │
  │─── 문제 입력 ──►│                  │               │              │              │
  │               │─── run(problem) ─►│               │              │              │
  │               │                  │               │              │              │
  │               │                  │─ evaluate() ──►│              │              │
  │               │                  │─ evaluate() ──────────────────►              │
  │               │                  │               │              │              │
  │               │                  │               │─ API call ───────────────────►│
  │               │                  │               │              │─ API call ────►│
  │               │                  │               │              │              │
  │               │                  │               │◄── response ─────────────────│
  │               │                  │               │              │◄── response ──│
  │               │                  │               │              │              │
  │               │                  │◄─ JudgeOutput─│              │              │
  │               │                  │◄─ JudgeOutput──────────────────              │
  │               │                  │               │              │              │
  │               │                  │─ consolidate()│              │              │
  │               │                  │               │              │              │
  │               │◄── EvaluationReport              │              │              │
  │               │                  │               │              │              │
  │◄── CLI Report─│                  │               │              │              │
```

---

## 6. CLI 인터페이스 설계

### 6.1 실행 방식

```bash
# 대화형 입력
python main.py

# 파일에서 문제 읽기
python main.py --file problem.txt

# 도메인 힌트 지정
python main.py --domain NLP --type code
```

### 6.2 CLI 출력 레이아웃 (rich 기반)

```
╔══════════════════════════════════════════════════════╗
║         AI 문제 평가 리포트                           ║
╠══════════════════════════════════════════════════════╣
║ 문제 요약: Attention 메커니즘을 PyTorch로 구현하시오  ║
╚══════════════════════════════════════════════════════╝

┌─────────────────────────────────────────────────────┐
│ Judge A │ 1년차 ML 엔지니어                          │
├─────────────────────────────────────────────────────┤
│ [풀이]                                               │
│ PyTorch의 nn.MultiheadAttention을 활용하여...        │
│                                                     │
│ [난이도] ★★★★☆ (4/5)                               │
│   개념: 상 │ 구현: 상 │ 수학: 중                     │
│   근거: Attention의 수식 이해가 필요하며...            │
│   자가 평가: 도전적                                  │
│                                                     │
│ [개선 제안]                                          │
│  1. 라이브러리 API 사용으로 제한                      │
│     → 구현 부담 없이 개념 이해에 집중 가능            │
│  2. ...                                             │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│ Judge B │ 5년차 딥러닝 엔지니어                       │
├─────────────────────────────────────────────────────┤
│ [풀이]                                               │
│ Scaled Dot-Product Attention은 Q, K, V 행렬에...    │
│                                                     │
│ [난이도] ★★☆☆☆ (2/5)                               │
│   개념: 중 │ 구현: 하 │ 수학: 중                     │
│   근거: 시니어 관점에서 기본 구현은 표준 코드이며...   │
│   자가 평가: 쉬움                                    │
│                                                     │
│ [개선 제안]                                          │
│  1. Flash Attention 구현으로 심화                    │
│     → 메모리 효율 최적화 관점 학습 가능              │
│  2. ...                                             │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│ 종합 분석                                            │
├─────────────────────────────────────────────────────┤
│ 난이도 점수 차이: 2점 (Judge A: 4점 / Judge B: 2점)  │
│ 해석: 두 수준 간 격차가 커 특정 레벨에 편향된 문제    │
│ 권장 대상: 2~3년차 ML 엔지니어                       │
│ 공통 개선 방향:                                      │
│  - 수학적 배경 설명을 문제에 포함 권장               │
│ 처리 시간: 12.3초                                   │
└─────────────────────────────────────────────────────┘
```

---

## 7. 에러 처리 설계 (Error Handling)

### 7.1 에러 유형 및 처리

| 에러 유형 | 발생 조건 | 처리 방식 |
|-----------|-----------|-----------|
| `asyncio.TimeoutError` | 에이전트 응답 25초 초과 | 해당 에이전트 결과 없이 부분 리포트 반환 |
| `anthropic.APIError` | API 키 오류, 서버 오류 | 오류 메시지 출력 후 프로그램 종료 |
| `ParseError` | XML 파싱 실패 | raw 응답 저장 후 재파싱 1회 재시도 |
| `ValidationError` | 난이도 점수 범위 초과 등 | Pydantic 기본값으로 대체 후 경고 출력 |
| 빈 문제 입력 | `len(problem) < 10` | 입력 시점 즉시 거부, 재입력 요청 |

### 7.2 부분 실패 시나리오

한 Judge가 실패해도 나머지 Judge의 결과는 출력:

```python
results = await asyncio.gather(
    judge_a.evaluate(problem),
    judge_b.evaluate(problem),
    return_exceptions=True   # 예외를 결과로 반환
)

for i, result in enumerate(results):
    if isinstance(result, Exception):
        print(f"[경고] Judge {'A' if i==0 else 'B'} 평가 실패: {result}")
```

---

## 8. 프롬프트 캐싱 설계 (Prompt Caching)

Anthropic의 Prompt Caching은 동일 prefix 5분 내 재호출 시 비용을 90% 절감한다.

### 8.1 캐싱 적용 구조

```
[캐싱 대상: 시스템 프롬프트 전체]          [비캐싱: 문제마다 다름]
┌──────────────────────────────┐           ┌──────────────────────┐
│ system (cache_control=ephemeral)         │ user message         │
│   - 페르소나 정의             │           │   - 문제 원문        │
│   - 지식 범위                 │           │   - 도메인 힌트      │
│   - 출력 형식                 │           │   - 컨텍스트         │
│   - Few-shot 예시             │           └──────────────────────┘
└──────────────────────────────┘
```

### 8.2 캐시 효율 추정

| 항목 | 값 |
|------|-----|
| 시스템 프롬프트 토큰 (Judge A + B) | ~800 tokens each |
| 캐시 히트 시 절감 | 입력 토큰의 ~90% |
| 동일 세션 10회 호출 시 절감 비율 | 약 72% 비용 절감 |

---

## 9. 테스트 전략 (Test Strategy)

### 9.1 단위 테스트

```python
# tests/unit/test_models.py
def test_judge_output_score_range():
    with pytest.raises(ValidationError):
        DifficultyAssessment(score=6, ...)  # 범위 초과

def test_parse_valid_xml():
    raw = "<solution>풀이</solution><difficulty>...</difficulty>..."
    result = parse_judge_output(raw, "judge_a", "1년차 ML 엔지니어")
    assert result.solution == "풀이"
```

### 9.2 통합 테스트 (Mock 기반)

```python
# tests/integration/test_agents.py
@pytest.mark.asyncio
async def test_orchestrator_parallel(mocker):
    # Anthropic API를 mock으로 대체
    mocker.patch("anthropic.AsyncAnthropic.messages.create",
                 side_effect=[MOCK_JUDGE_A_RESPONSE, MOCK_JUDGE_B_RESPONSE])

    orchestrator = Orchestrator()
    report = await orchestrator.run(ProblemInput(problem="배치 정규화를 설명하시오"))

    assert report.judge_a.difficulty.score in range(1, 6)
    assert report.judge_b.difficulty.score in range(1, 6)
    assert len(report.judge_a.suggestions) >= 2
```

### 9.3 E2E 테스트 문제 세트

| # | 문제 유형 | 예시 문제 | 예상 Judge A 난이도 | 예상 Judge B 난이도 |
|---|-----------|-----------|---------------------|---------------------|
| 1 | 개념형 | "드롭아웃(Dropout)의 역할을 설명하시오" | 2 | 1 |
| 2 | 코드형 | "PyTorch로 선형회귀를 구현하시오" | 2 | 1 |
| 3 | 수학형 | "Cross Entropy Loss를 수식으로 유도하시오" | 4 | 2 |
| 4 | 설계형 | "추천 시스템 아키텍처를 설계하시오" | 4 | 3 |
| 5 | 고급 | "Flash Attention의 메모리 복잡도 개선 원리를 설명하시오" | 5 | 3 |

---

## 10. 확장 설계 (Future Extension Points)

### 10.1 페르소나 플러그인 구조

Phase 3에서 YAML 파일로 페르소나를 정의하고 동적 로드:

```yaml
# personas/junior_ml.yaml
id: judge_a
label: "1년차 ML 엔지니어"
known_topics:
  - scikit-learn
  - PyTorch basics
unknown_topics:
  - Transformer internals
  - Distributed training
temperature: 0.8
```

```python
# 동적 로드
for persona_file in glob("personas/*.yaml"):
    judges.append(JudgeAgent.from_yaml(persona_file))
```

### 10.2 토론 라운드 (Debate Round)

두 에이전트가 서로의 풀이를 읽고 검토하는 2차 라운드:

```
Round 1: Judge A 풀이 + Judge B 풀이 (병렬)
            ↓
Round 2: Judge A가 Judge B 풀이 검토
          Judge B가 Judge A 풀이 검토 (병렬)
            ↓
Round 3: 최종 의견 조정 (Orchestrator)
```

### 10.3 FastAPI 확장 인터페이스

```python
# server/api.py
@app.post("/evaluate", response_model=EvaluationReport)
async def evaluate_problem(input: ProblemInput):
    return await orchestrator.run(input)

# 스트리밍 버전
@app.post("/evaluate/stream")
async def evaluate_stream(input: ProblemInput):
    async def generate():
        async for chunk in orchestrator.stream(input):
            yield f"data: {chunk.json()}\n\n"
    return StreamingResponse(generate(), media_type="text/event-stream")
```

---

*이 설계서는 구현 과정에서 발견되는 기술적 제약에 따라 업데이트됩니다.*
