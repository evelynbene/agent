import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from models.input import ProblemInput
from agents.orchestrator import Orchestrator

MOCK_RESPONSE = """
<solution>
배치 정규화는 각 미니배치에서 평균과 분산을 구해 정규화합니다.
</solution>

<difficulty>
  <score>2</score>
  <concept>중</concept>
  <implementation>하</implementation>
  <math>하</math>
  <rationale>기본 개념 수준의 문제입니다.</rationale>
  <self_assessment>적정</self_assessment>
</difficulty>

<suggestions>
  <suggestion id="1">
    <content>코드 구현 추가</content>
    <effect>실습 가능</effect>
    <example>PyTorch로 BatchNorm을 직접 구현하시오.</example>
  </suggestion>
  <suggestion id="2">
    <content>수식 유도 추가</content>
    <effect>이론 이해</effect>
    <example>BN의 역전파 수식을 유도하시오.</example>
  </suggestion>
</suggestions>
"""


def make_mock_message():
    content_block = MagicMock()
    content_block.text = MOCK_RESPONSE
    msg = MagicMock()
    msg.content = [content_block]
    return msg


@pytest.mark.asyncio
async def test_orchestrator_parallel():
    mock_response = make_mock_message()

    with patch("anthropic.AsyncAnthropic") as MockClient:
        instance = MockClient.return_value
        instance.messages = MagicMock()
        instance.messages.create = AsyncMock(return_value=mock_response)

        orch = Orchestrator()
        orch.judge_a.client = instance
        orch.judge_b.client = instance

        problem = ProblemInput(problem="배치 정규화(Batch Normalization)의 역할을 설명하시오.")
        report = await orch.run(problem)

    assert report.judge_a.difficulty.score in range(1, 6)
    assert report.judge_b.difficulty.score in range(1, 6)
    assert len(report.judge_a.suggestions) >= 1
    assert report.elapsed_seconds >= 0


@pytest.mark.asyncio
async def test_orchestrator_timeout():
    async def slow_evaluate(*args, **kwargs):
        await asyncio.sleep(100)

    with patch("anthropic.AsyncAnthropic"):
        orch = Orchestrator()
        orch.judge_a.evaluate = slow_evaluate
        orch.judge_b.evaluate = slow_evaluate

        problem = ProblemInput(problem="배치 정규화(Batch Normalization)의 역할을 설명하시오.")
        with pytest.raises(RuntimeError, match="시간 초과"):
            await orch._run_with_timeout(orch.judge_a, problem, timeout=1)
