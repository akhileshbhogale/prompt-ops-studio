from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class JudgeResult:
    score: float
    confidence: float | None
    reason: str
    failure_tags: list[str]
    raw_response: dict[str, object]


class JudgeAdapter(ABC):
    @abstractmethod
    def evaluate(
        self,
        *,
        model_name: str,
        rubric: str,
        input_payload: dict[str, object],
        timeout_ms: int,
    ) -> JudgeResult:
        raise NotImplementedError


class JudgeAdapterRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, JudgeAdapter] = {}

    def register(self, provider: str, adapter: JudgeAdapter) -> None:
        self._adapters[provider] = adapter

    def get(self, provider: str) -> JudgeAdapter | None:
        return self._adapters.get(provider)

    def providers(self) -> list[str]:
        return sorted(self._adapters.keys())
