from agents.base_judge import BaseJudgeAgent
from agents.parser import parse_judge_output
from prompts.judge_a_system import JUDGE_A_SYSTEM_PROMPT
from models.output import JudgeOutput


class JudgeAAgent(BaseJudgeAgent):
    @property
    def judge_id(self) -> str:
        return "judge_a"

    @property
    def persona_label(self) -> str:
        return "1년차 ML 엔지니어"

    @property
    def system_prompt(self) -> str:
        return JUDGE_A_SYSTEM_PROMPT

    def _parse_response(self, raw: str) -> JudgeOutput:
        return parse_judge_output(raw, judge_id="judge_a", persona_label=self.persona_label)
