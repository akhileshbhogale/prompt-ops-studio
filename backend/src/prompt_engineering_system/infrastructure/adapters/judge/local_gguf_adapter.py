from langchain_openai import ChatOpenAI

from prompt_engineering_system.infrastructure.adapters.judge.base import (
    JudgeAdapter,
    JudgeResult,
)
from prompt_engineering_system.infrastructure.adapters.judge.langchain_common import (
    build_judge_prompt,
    parse_judge_response,
)


class LocalGGUFJudgeAdapter(JudgeAdapter):
    def __init__(self, *, base_url: str | None, api_key: str | None) -> None:
        self._base_url = base_url
        self._api_key = api_key or "local"

    def evaluate(
        self,
        *,
        model_name: str,
        rubric: str,
        input_payload: dict[str, object],
        timeout_ms: int,
    ) -> JudgeResult:
        if not self._base_url:
            raise ValueError(
                "LOCAL_LLM_BASE_URL is not configured for provider 'local_gguf'."
            )
        model = ChatOpenAI(
            model=model_name,
            base_url=self._base_url,
            api_key=self._api_key,
            timeout=timeout_ms / 1000.0,
        )
        prompt = build_judge_prompt(rubric=rubric, input_payload=input_payload)
        response = model.invoke(prompt)
        return parse_judge_response(raw_content=response.content, rubric=rubric)
