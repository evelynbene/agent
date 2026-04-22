import anthropic
from abc import ABC, abstractmethod
from models.input import ProblemInput
from models.output import JudgeOutput
from prompts.user_template import USER_MESSAGE_TEMPLATE
from config import MODEL, MAX_TOKENS


class BaseJudgeAgent(ABC):
    def __init__(self, client: anthropic.AsyncAnthropic):
        self.client = client
        self.model = MODEL

    @property
    @abstractmethod
    def judge_id(self) -> str: ...

    @property
    @abstractmethod
    def persona_label(self) -> str: ...

    @property
    @abstractmethod
    def system_prompt(self) -> str: ...

    async def evaluate(self, problem: ProblemInput) -> JudgeOutput:
        user_message = self._build_user_message(problem)
        response = await self.client.messages.create(
            model=self.model,
            max_tokens=MAX_TOKENS,
            system=self._build_cached_system(),
            messages=[{"role": "user", "content": user_message}],
        )
        raw = response.content[0].text
        return self._parse_response(raw)

    def _build_cached_system(self) -> list[dict]:
        return [
            {
                "type": "text",
                "text": self.system_prompt,
                "cache_control": {"type": "ephemeral"},
            }
        ]

    def _build_user_message(self, problem: ProblemInput) -> str:
        return USER_MESSAGE_TEMPLATE.format(
            problem=problem.problem,
            domain=problem.domain,
            context=problem.context or "없음",
        )

    @abstractmethod
    def _parse_response(self, raw: str) -> JudgeOutput: ...
