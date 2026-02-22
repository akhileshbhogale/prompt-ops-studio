from prompt_engineering_system.application.errors import ExternalServiceError
from prompt_engineering_system.core.config import Settings
from prompt_engineering_system.infrastructure.adapters.judge import JudgeAdapterRegistry, JudgeResult


class JudgeService:
    def __init__(self, *, registry: JudgeAdapterRegistry, settings: Settings) -> None:
        self._registry = registry
        self._settings = settings

    def evaluate(
        self,
        *,
        rubric: str,
        input_payload: dict[str, object],
        provider: str | None = None,
        model_name: str | None = None,
    ) -> JudgeResult:
        selected_provider = provider or self._settings.default_judge_provider
        selected_model = model_name or self._settings.default_judge_model
        adapter = self._registry.get(selected_provider)
        if adapter is None:
            raise ExternalServiceError(f"Unsupported judge provider: {selected_provider}")
        return adapter.evaluate(
            model_name=selected_model,
            rubric=rubric,
            input_payload=input_payload,
            timeout_ms=self._settings.judge_timeout_ms,
        )

