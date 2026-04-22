from pydantic import BaseModel, Field
from typing import Literal


class ImprovementSuggestion(BaseModel):
    suggestion: str
    expected_effect: str
    revised_example: str


class DifficultyAssessment(BaseModel):
    score: int = Field(..., ge=1, le=5)
    concept_difficulty: Literal["하", "중", "상"]
    implementation_difficulty: Literal["하", "중", "상"]
    math_difficulty: Literal["하", "중", "상"]
    rationale: str
    self_assessment: Literal["쉬움", "적정", "도전적"]


class JudgeOutput(BaseModel):
    judge_id: Literal["judge_a", "judge_b"]
    persona_label: str
    solution: str
    difficulty: DifficultyAssessment
    suggestions: list[ImprovementSuggestion]
    raw_response: str


class ConsolidatedAnalysis(BaseModel):
    score_gap: int
    gap_interpretation: str
    recommended_target: str
    common_suggestions: list[str]
    problem_quality_notes: str


class EvaluationReport(BaseModel):
    problem_summary: str
    judge_a: JudgeOutput
    judge_b: JudgeOutput
    consolidated: ConsolidatedAnalysis
    elapsed_seconds: float
