from abc import ABC, abstractmethod
from uuid import UUID

from prompt_engineering_system.domain.entities import (
    EvalResult,
    EvalSuite,
    EvaluationRun,
    ModelRun,
    OutputSchema,
    PromptSpec,
    PromptVersion,
    UseCase,
)


class UseCaseRepository(ABC):
    @abstractmethod
    def create(
        self,
        *,
        name: str,
        domain: str,
        objective: str,
        constraints_json: dict[str, object],
        risk_tier: str,
        owner_team: str | None,
    ) -> UseCase:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, use_case_id: UUID) -> UseCase | None:
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> list[UseCase]:
        raise NotImplementedError


class OutputSchemaRepository(ABC):
    @abstractmethod
    def create(self, *, name: str, version: str, schema_json: dict[str, object]) -> OutputSchema:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, output_schema_id: UUID) -> OutputSchema | None:
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> list[OutputSchema]:
        raise NotImplementedError


class PromptSpecRepository(ABC):
    @abstractmethod
    def create(
        self,
        *,
        use_case_id: UUID,
        schema_id: str | None,
        output_schema_id: UUID | None,
        instruction_blocks: list[dict[str, object]],
        tool_policy: dict[str, object],
        rag_policy: dict[str, object],
    ) -> PromptSpec:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, prompt_spec_id: UUID) -> PromptSpec | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_use_case(self, use_case_id: UUID) -> list[PromptSpec]:
        raise NotImplementedError


class PromptVersionRepository(ABC):
    @abstractmethod
    def create(
        self,
        *,
        prompt_spec_id: UUID,
        semantic_version: str,
        text_template: str,
        variables: list[str],
        parent_version_id: UUID | None,
        mutation_metadata: dict[str, object],
        status: str,
    ) -> PromptVersion:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, prompt_version_id: UUID) -> PromptVersion | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_prompt_spec(self, prompt_spec_id: UUID) -> list[PromptVersion]:
        raise NotImplementedError

    @abstractmethod
    def get_latest_by_prompt_spec(self, prompt_spec_id: UUID) -> PromptVersion | None:
        raise NotImplementedError

    @abstractmethod
    def update_status(self, *, prompt_version_id: UUID, status: str) -> PromptVersion | None:
        raise NotImplementedError


class ModelRunRepository(ABC):
    @abstractmethod
    def create(
        self,
        *,
        prompt_version_id: UUID,
        model_provider: str,
        model_name: str,
        params_json: dict[str, object],
        input_hash: str | None,
        output_text: str | None,
        tokens_in: int | None,
        tokens_out: int | None,
        latency_ms: int | None,
        cost_usd: float | None,
    ) -> ModelRun:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, model_run_id: UUID) -> ModelRun | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_prompt_version(self, prompt_version_id: UUID) -> list[ModelRun]:
        raise NotImplementedError


class EvalSuiteRepository(ABC):
    @abstractmethod
    def create(
        self,
        *,
        use_case_id: UUID,
        name: str,
        dataset_ref: str,
        cases_json: list[dict[str, object]],
        metric_defs_json: list[dict[str, object]],
        judge_config_json: dict[str, object],
    ) -> EvalSuite:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, eval_suite_id: UUID) -> EvalSuite | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_use_case(self, use_case_id: UUID) -> list[EvalSuite]:
        raise NotImplementedError


class EvaluationRunRepository(ABC):
    @abstractmethod
    def create(
        self,
        *,
        eval_suite_id: UUID,
        prompt_version_id: UUID,
        status: str,
        summary_json: dict[str, object],
    ) -> EvaluationRun:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, evaluation_run_id: UUID) -> EvaluationRun | None:
        raise NotImplementedError

    @abstractmethod
    def list_by_eval_suite(self, eval_suite_id: UUID) -> list[EvaluationRun]:
        raise NotImplementedError

    @abstractmethod
    def update_summary(
        self,
        *,
        evaluation_run_id: UUID,
        status: str,
        summary_json: dict[str, object],
    ) -> EvaluationRun | None:
        raise NotImplementedError


class EvalResultRepository(ABC):
    @abstractmethod
    def create(
        self,
        *,
        run_id: UUID,
        evaluation_run_id: UUID | None,
        metric_name: str,
        score: float,
        confidence: float | None,
        failure_tags: list[str],
        judge_trace_json: dict[str, object],
    ) -> EvalResult:
        raise NotImplementedError

    @abstractmethod
    def list_by_evaluation_run(self, evaluation_run_id: UUID) -> list[EvalResult]:
        raise NotImplementedError
