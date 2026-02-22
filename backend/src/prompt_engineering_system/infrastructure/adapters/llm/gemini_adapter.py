from langchain_google_genai import ChatGoogleGenerativeAI

from prompt_engineering_system.infrastructure.adapters.llm.base import (
    LLMAdapter,
    LLMInvocationResult,
)
from prompt_engineering_system.infrastructure.adapters.llm.langchain_common import (
    parse_message_text,
    parse_usage_metadata,
)


class GeminiLLMAdapter(LLMAdapter):
    def invoke(
        self,
        *,
        model_name: str,
        prompt: str,
        params: dict[str, object],
        timeout_ms: int,
    ) -> LLMInvocationResult:
        model = ChatGoogleGenerativeAI(
            model=model_name,
            timeout=timeout_ms / 1000.0,
            **params,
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
