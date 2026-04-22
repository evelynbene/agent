import re
from models.output import JudgeOutput, DifficultyAssessment, ImprovementSuggestion
from typing import Literal


def extract_tag(text: str, tag: str) -> str:
    pattern = rf"<{tag}>(.*?)</{tag}>"
    match = re.search(pattern, text, re.DOTALL)
    return match.group(1).strip() if match else ""


def _coerce_difficulty(value: str) -> Literal["하", "중", "상"]:
    value = value.strip()
    if value in ("하", "중", "상"):
        return value
    mapping = {"low": "하", "mid": "중", "high": "상", "1": "하", "2": "중", "3": "상"}
    return mapping.get(value.lower(), "중")


def _coerce_self_assessment(value: str) -> Literal["쉬움", "적정", "도전적"]:
    value = value.strip()
    if value in ("쉬움", "적정", "도전적"):
        return value
    mapping = {"easy": "쉬움", "medium": "적정", "hard": "도전적", "challenging": "도전적"}
    return mapping.get(value.lower(), "적정")


def parse_judge_output(
    raw: str,
    judge_id: Literal["judge_a", "judge_b"],
    persona_label: str,
) -> JudgeOutput:
    solution = extract_tag(raw, "solution")

    diff_block = extract_tag(raw, "difficulty")
    score_str = extract_tag(diff_block, "score")
    try:
        score = max(1, min(5, int(score_str)))
    except (ValueError, TypeError):
        score = 3

    difficulty = DifficultyAssessment(
        score=score,
        concept_difficulty=_coerce_difficulty(extract_tag(diff_block, "concept")),
        implementation_difficulty=_coerce_difficulty(
            extract_tag(diff_block, "implementation")
        ),
        math_difficulty=_coerce_difficulty(extract_tag(diff_block, "math")),
        rationale=extract_tag(diff_block, "rationale") or "평가 근거 없음",
        self_assessment=_coerce_self_assessment(
            extract_tag(diff_block, "self_assessment")
        ),
    )

    suggestions_raw = re.findall(
        r'<suggestion id="\d+">(.*?)</suggestion>', raw, re.DOTALL
    )
    suggestions = [
        ImprovementSuggestion(
            suggestion=extract_tag(s, "content") or "내용 없음",
            expected_effect=extract_tag(s, "effect") or "효과 없음",
            revised_example=extract_tag(s, "example") or "예시 없음",
        )
        for s in suggestions_raw
    ]

    if not suggestions:
        suggestions = [
            ImprovementSuggestion(
                suggestion="파싱 실패로 제안 없음",
                expected_effect="-",
                revised_example="-",
            )
        ]

    return JudgeOutput(
        judge_id=judge_id,
        persona_label=persona_label,
        solution=solution or "풀이를 파싱할 수 없습니다.",
        difficulty=difficulty,
        suggestions=suggestions,
        raw_response=raw,
    )
