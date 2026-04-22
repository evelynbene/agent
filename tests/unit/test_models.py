import pytest
from pydantic import ValidationError
from models.input import ProblemInput
from models.output import DifficultyAssessment, JudgeOutput, ImprovementSuggestion


def test_problem_input_valid():
    p = ProblemInput(problem="Batch Normalization의 원리를 설명하시오.")
    assert p.domain == "auto"
    assert p.context is None


def test_problem_input_too_short():
    with pytest.raises(ValidationError):
        ProblemInput(problem="짧음")


def test_problem_input_too_long():
    with pytest.raises(ValidationError):
        ProblemInput(problem="a" * 4001)


def test_difficulty_score_range():
    with pytest.raises(ValidationError):
        DifficultyAssessment(
            score=6,
            concept_difficulty="중",
            implementation_difficulty="중",
            math_difficulty="중",
            rationale="근거",
            self_assessment="적정",
        )


def test_difficulty_score_zero():
    with pytest.raises(ValidationError):
        DifficultyAssessment(
            score=0,
            concept_difficulty="중",
            implementation_difficulty="중",
            math_difficulty="중",
            rationale="근거",
            self_assessment="적정",
        )


def test_difficulty_valid():
    d = DifficultyAssessment(
        score=3,
        concept_difficulty="중",
        implementation_difficulty="상",
        math_difficulty="하",
        rationale="근거",
        self_assessment="도전적",
    )
    assert d.score == 3


def make_suggestion():
    return ImprovementSuggestion(
        suggestion="제안",
        expected_effect="효과",
        revised_example="예시",
    )


def make_judge_output(judge_id="judge_a"):
    return JudgeOutput(
        judge_id=judge_id,
        persona_label="1년차 ML 엔지니어",
        solution="풀이 내용",
        difficulty=DifficultyAssessment(
            score=3,
            concept_difficulty="중",
            implementation_difficulty="중",
            math_difficulty="중",
            rationale="근거",
            self_assessment="적정",
        ),
        suggestions=[make_suggestion()],
        raw_response="<raw/>",
    )


def test_judge_output_valid():
    j = make_judge_output("judge_a")
    assert j.judge_id == "judge_a"
    assert len(j.suggestions) == 1


def test_judge_output_invalid_id():
    with pytest.raises(ValidationError):
        make_judge_output("judge_c")
