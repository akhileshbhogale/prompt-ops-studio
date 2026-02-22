from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class LLMInvocationResult:
    output_text: str
    tokens_in: int | None = None
    tokens_out: int | None = None
    cost_usd: float | None = None


class LLMAdapter(ABC):
    @abstractmethod
    def invoke(
        self,
        *,
        model_name: str,
        prompt: str,
        params: dict[str, object],
        timeout_ms: int,
    ) -> LLMInvocationResult:
        raise NotImplementedError


class LLMAdapterRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, LLMAdapter] = {}

    def register(self, provider: str, adapter: LLMAdapter) -> None:
        self._adapters[provider] = adapter

    def get(self, provider: str) -> LLMAdapter | None:
        return self._adapters.get(provider)

    def providers(self) -> list[str]:
        return sorted(self._adapters.keys())
