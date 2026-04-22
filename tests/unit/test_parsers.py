import pytest
from agents.parser import extract_tag, parse_judge_output

VALID_XML = """
<solution>
배치 정규화는 미니배치 단위로 평균과 분산을 계산합니다.
</solution>

<difficulty>
  <score>3</score>
  <concept>중</concept>
  <implementation>상</implementation>
  <math>중</math>
  <rationale>이 문제는 중급 수준입니다. 개념 이해와 구현 능력이 모두 필요합니다.</rationale>
  <self_assessment>도전적</self_assessment>
</difficulty>

<suggestions>
  <suggestion id="1">
    <content>sklearn으로 제한</content>
    <effect>입문자도 가능</effect>
    <example>sklearn의 StandardScaler를 사용하시오.</example>
  </suggestion>
  <suggestion id="2">
    <content>수학 유도 추가</content>
    <effect>이론 학습에 도움</effect>
    <example>BN의 역전파 수식을 유도하시오.</example>
  </suggestion>
</suggestions>
"""


def test_extract_tag_found():
    assert extract_tag(VALID_XML, "solution") != ""


def test_extract_tag_missing():
    assert extract_tag(VALID_XML, "nonexistent") == ""


def test_parse_judge_output_solution():
    result = parse_judge_output(VALID_XML, "judge_a", "1년차 ML 엔지니어")
    assert "배치 정규화" in result.solution


def test_parse_judge_output_difficulty():
    result = parse_judge_output(VALID_XML, "judge_a", "1년차 ML 엔지니어")
    assert result.difficulty.score == 3
    assert result.difficulty.concept_difficulty == "중"
    assert result.difficulty.self_assessment == "도전적"


def test_parse_judge_output_suggestions():
    result = parse_judge_output(VALID_XML, "judge_a", "1년차 ML 엔지니어")
    assert len(result.suggestions) == 2
    assert "sklearn" in result.suggestions[0].suggestion


def test_parse_judge_output_judge_id():
    result = parse_judge_output(VALID_XML, "judge_b", "5년차 딥러닝 엔지니어")
    assert result.judge_id == "judge_b"
    assert result.persona_label == "5년차 딥러닝 엔지니어"


def test_parse_invalid_score_clamps():
    broken = VALID_XML.replace("<score>3</score>", "<score>99</score>")
    result = parse_judge_output(broken, "judge_a", "테스트")
    assert 1 <= result.difficulty.score <= 5


def test_parse_missing_solution():
    no_solution = VALID_XML.replace("<solution>", "").replace("</solution>", "")
    result = parse_judge_output(no_solution, "judge_a", "테스트")
    assert result.solution != ""
