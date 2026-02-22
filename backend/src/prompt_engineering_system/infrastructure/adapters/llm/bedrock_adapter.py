from langchain_aws import ChatBedrock

from prompt_engineering_system.infrastructure.adapters.llm.base import (
    LLMAdapter,
    LLMInvocationResult,
)
from prompt_engineering_system.infrastructure.adapters.llm.langchain_common import (
    parse_message_text,
    parse_usage_metadata,
)


class BedrockLLMAdapter(LLMAdapter):
    def invoke(
        self,
        *,
        model_name: str,
        prompt: str,
        params: dict[str, object],
        timeout_ms: int,
    ) -> LLMInvocationResult:
        model = ChatBedrock(
            model_id=model_name,
            model_kwargs=params,
        )
        response = model.invoke(
            prompt,
            config={"metadata": {"timeout_ms": timeout_ms}},
        )
        output_text = parse_message_text(response.content)
        tokens_in, tokens_out = parse_usage_metadata(response)
        return LLMInvocationResult(
            output_text=output_text,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cost_usd=None,
        )
