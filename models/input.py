from pydantic import BaseModel, Field
from typing import Literal


class ProblemInput(BaseModel):
    problem: str = Field(
        ...,
        min_length=10,
        max_length=4000,
        description="평가할 AI/ML 문제 원문",
    )
    domain: Literal["NLP", "CV", "RL", "ML_general", "DL_general", "auto"] = "auto"
    problem_type: Literal["concept", "code", "math", "design", "auto"] = "auto"
    context: str | None = Field(
        default=None,
        max_length=500,
        description="문제 출제 배경 (면접용, 시험용 등)",
    )
