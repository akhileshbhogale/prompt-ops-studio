from langchain_aws import ChatBedrock

from prompt_engineering_system.infrastructure.adapters.judge.base import (
    JudgeAdapter,
    JudgeResult,
)
from prompt_engineering_system.infrastructure.adapters.judge.langchain_common import (
    build_judge_prompt,
    parse_judge_response,
)


class BedrockJudgeAdapter(JudgeAdapter):
    def evaluate(
        self,
        *,
        model_name: str,
        rubric: str,
        input_payload: dict[str, object],
        timeout_ms: int,
    ) -> JudgeResult:
        model = ChatBedrock(model_id=model_name)
        prompt = build_judge_prompt(rubric=rubric, input_payload=input_payload)
        response = model.invoke(
            prompt,
            config={"metadata": {"timeout_ms": timeout_ms}},
        )
        return parse_judge_response(raw_content=response.content, rubric=rubric)
