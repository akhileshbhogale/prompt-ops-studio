from langchain_google_genai import ChatGoogleGenerativeAI

from prompt_engineering_system.infrastructure.adapters.judge.base import (
    JudgeAdapter,
    JudgeResult,
)
from prompt_engineering_system.infrastructure.adapters.judge.langchain_common import (
    build_judge_prompt,
    parse_judge_response,
)


class GeminiJudgeAdapter(JudgeAdapter):
    def evaluate(
        self,
        *,
        model_name: str,
        rubric: str,
        input_payload: dict[str, object],
        timeout_ms: int,
    ) -> JudgeResult:
        model = ChatGoogleGenerativeAI(
            model=model_name,
            timeout=timeout_ms / 1000.0,
        )
        prompt = build_judge_prompt(rubric=rubric, input_payload=input_payload)
        response = model.invoke(prompt)
        return parse_judge_response(raw_content=response.content, rubric=rubric)
