from prompt_engineering_system.infrastructure.adapters.llm.base import (
    LLMAdapter,
    LLMInvocationResult,
)


class MockLLMAdapter(LLMAdapter):
    def invoke(
        self,
        *,
        model_name: str,
        prompt: str,
        params: dict[str, object],
        timeout_ms: int,
    ) -> LLMInvocationResult:
        del timeout_ms
        del params
        response = f"[{model_name}] {prompt}"
        return LLMInvocationResult(
            output_text=response,
            tokens_in=max(1, len(prompt) // 4),
            tokens_out=max(1, len(response) // 4),
            cost_usd=0.0,
        )
