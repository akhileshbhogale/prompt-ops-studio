import hashlib
import json
import time
from uuid import UUID

from prompt_engineering_system.application.errors import EntityNotFoundError, ExternalServiceError
from prompt_engineering_system.application.services.prompt_version_service import PromptVersionService
from prompt_engineering_system.core.config import Settings
from prompt_engineering_system.domain.entities import ModelRun
from prompt_engineering_system.domain.repositories import ModelRunRepository
from prompt_engineering_system.infrastructure.adapters.llm import LLMAdapterRegistry


class PromptRunService:
    def __init__(
        self,
        *,
        model_run_repository: ModelRunRepository,
        prompt_version_service: PromptVersionService,
        adapter_registry: LLMAdapterRegistry,
        settings: Settings,
    ) -> None:
        self._model_run_repository = model_run_repository
        self._prompt_version_service = prompt_version_service
        self._adapter_registry = adapter_registry
        self._settings = settings

    def execute_prompt_run(
        self,
        *,
        prompt_version_id: UUID,
        inputs: dict[str, object],
        model_provider: str | None,
        model_name: str | None,
        params_json: dict[str, object] | None,
    ) -> ModelRun:
        provider = model_provider or self._settings.default_model_provider
        model = model_name or self._settings.default_model_name
        params = params_json or {}
        adapter = self._adapter_registry.get(provider)
        if adapter is None:
            raise ExternalServiceError(f"Unsupported model provider: {provider}")

        rendered_prompt = self._prompt_version_service.render_prompt(
            prompt_version_id=prompt_version_id,
            inputs=inputs,
        )
        input_hash = self._compute_input_hash(rendered_prompt, params)

        attempts = self._settings.model_max_retries + 1
        last_error: Exception | None = None
        for _ in range(attempts):
            try:
                started = time.perf_counter()
                result = adapter.invoke(
                    model_name=model,
                    prompt=rendered_prompt,
                    params=params,
                    timeout_ms=self._settings.model_timeout_ms,
                )
                elapsed_ms = int((time.perf_counter() - started) * 1000)
                return self._model_run_repository.create(
                    prompt_version_id=prompt_version_id,
                    model_provider=provider,
                    model_name=model,
                    params_json=params,
                    input_payload_json=inputs,
                    input_hash=input_hash,
                    output_text=result.output_text,
                    tokens_in=result.tokens_in,
                    tokens_out=result.tokens_out,
                    latency_ms=elapsed_ms,
                    cost_usd=result.cost_usd,
                )
            except Exception as exc:  # noqa: BLE001
                last_error = exc
        raise ExternalServiceError(f"Model invocation failed after retries: {last_error}")

    def get_model_run(self, model_run_id: UUID) -> ModelRun | None:
        return self._model_run_repository.get_by_id(model_run_id)

    def list_model_runs(self, prompt_version_id: UUID) -> list[ModelRun]:
        if self._prompt_version_service.get_prompt_version(prompt_version_id) is None:
            raise EntityNotFoundError("Prompt version not found")
        return self._model_run_repository.list_by_prompt_version(prompt_version_id)

    @staticmethod
    def _compute_input_hash(prompt: str, params: dict[str, object]) -> str:
        payload = json.dumps({"prompt": prompt, "params": params}, sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()
