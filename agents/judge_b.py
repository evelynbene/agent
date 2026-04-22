from agents.base_judge import BaseJudgeAgent
from agents.parser import parse_judge_output
from prompts.judge_b_system import JUDGE_B_SYSTEM_PROMPT
from models.output import JudgeOutput


class JudgeBAgent(BaseJudgeAgent):
    @property
    def judge_id(self) -> str:
        return "judge_b"

    @property
    def persona_label(self) -> str:
        return "5년차 딥러닝 엔지니어"

    @property
    def system_prompt(self) -> str:
        return JUDGE_B_SYSTEM_PROMPT

    def _parse_response(self, raw: str) -> JudgeOutput:
        return parse_judge_output(raw, judge_id="judge_b", persona_label=self.persona_label)
