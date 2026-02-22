from langchain_openai import ChatOpenAI

from prompt_engineering_system.infrastructure.adapters.llm.base import (
    LLMAdapter,
    LLMInvocationResult,
)
from prompt_engineering_system.infrastructure.adapters.llm.langchain_common import (
    parse_message_text,
    parse_usage_metadata,
)


class LocalGGUFLLMAdapter(LLMAdapter):
    def __init__(self, *, base_url: str | None, api_key: str | None) -> None:
        self._base_url = base_url
        self._api_key = api_key or "local"

    def invoke(
        self,
        *,
        model_name: str,
        prompt: str,
        params: dict[str, object],
        timeout_ms: int,
    ) -> LLMInvocationResult:
        if not self._base_url:
            raise ValueError(
                "LOCAL_LLM_BASE_URL is not configured for provider 'local_gguf'."
            )
        model = ChatOpenAI(
            model=model_name,
            base_url=self._base_url,
            api_key=self._api_key,
            timeout=timeout_ms / 1000.0,
            model_kwargs=params,
        )
        response = model.invoke(prompt)
        output_text = parse_message_text(response.content)
        tokens_in, tokens_out = parse_usage_metadata(response)
        return LLMInvocationResult(
            output_text=output_text,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cost_usd=None,
        )
