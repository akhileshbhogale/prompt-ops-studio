from functools import lru_cache

from fastapi import Depends
from sqlalchemy.orm import Session

from prompt_engineering_system.application.services.eval_suite_service import EvalSuiteService
from prompt_engineering_system.application.services.evaluation_service import EvaluationService
from prompt_engineering_system.application.services.feedback_service import FeedbackService
from prompt_engineering_system.application.services.hitl_service import HITLService
from prompt_engineering_system.application.services.judge_service import JudgeService
from prompt_engineering_system.application.services.output_schema_service import OutputSchemaService
from prompt_engineering_system.application.services.prompt_run_service import PromptRunService
from prompt_engineering_system.application.services.prompt_spec_service import PromptSpecService
from prompt_engineering_system.application.services.prompt_version_service import PromptVersionService
from prompt_engineering_system.application.services.prompt_workflow_service import (
    PromptWorkflowService,
)
from prompt_engineering_system.application.services.quality_directive_service import (
    QualityDirectiveService,
)
from prompt_engineering_system.application.services.quality_input_set_service import (
    QualityInputSetService,
)
from prompt_engineering_system.application.services.quality_optimization_run_service import (
    QualityOptimizationRunService,
)
from prompt_engineering_system.application.services.quality_run_service import QualityRunService
from prompt_engineering_system.application.services.use_case_service import UseCaseService
from prompt_engineering_system.application.services.workspace_service import WorkspaceService
from prompt_engineering_system.core.config import Settings, get_settings
from prompt_engineering_system.domain.repositories import (
    EvalResultRepository,
    EvalSuiteRepository,
    EvaluationRunRepository,
    FeedbackEventRepository,
    ModelRunRepository,
    OutputSchemaRepository,
    PromptSpecRepository,
    PromptVersionRepository,
    QualityDirectiveRepository,
    QualityInputSetRepository,
    QualityOptimizationRunRepository,
    QualityRunCaseResultRepository,
    QualityRunRepository,
    UseCaseRepository,
)
from prompt_engineering_system.infrastructure.db.session import get_db_session
from prompt_engineering_system.infrastructure.adapters.judge import (
    BedrockJudgeAdapter,
    GeminiJudgeAdapter,
    JudgeAdapterRegistry,
    LocalGGUFJudgeAdapter,
    MockJudgeAdapter,
    OllamaJudgeAdapter,
    OpenAIJudgeAdapter,
)
from prompt_engineering_system.infrastructure.adapters.llm import (
    BedrockLLMAdapter,
    GeminiLLMAdapter,
    LLMAdapterRegistry,
    LocalGGUFLLMAdapter,
    MockLLMAdapter,
    OllamaLLMAdapter,
    OpenAILLMAdapter,
)
from prompt_engineering_system.infrastructure.repositories import (
    SQLAlchemyEvalResultRepository,
    SQLAlchemyEvalSuiteRepository,
    SQLAlchemyEvaluationRunRepository,
    SQLAlchemyFeedbackEventRepository,
    SQLAlchemyModelRunRepository,
    SQLAlchemyOutputSchemaRepository,
    SQLAlchemyPromptSpecRepository,
    SQLAlchemyPromptVersionRepository,
    SQLAlchemyQualityDirectiveRepository,
    SQLAlchemyQualityInputSetRepository,
    SQLAlchemyQualityOptimizationRunRepository,
    SQLAlchemyQualityRunCaseResultRepository,
    SQLAlchemyQualityRunRepository,
    SQLAlchemyUseCaseRepository,
)
from prompt_engineering_system.infrastructure.observability import ObservabilityTracer
from prompt_engineering_system.workflows import GeneratePromptGraph, OptimizePromptGraph


def get_use_case_repository(db: Session = Depends(get_db_session)) -> UseCaseRepository:
    return SQLAlchemyUseCaseRepository(db)


def get_use_case_service(
    repository: UseCaseRepository = Depends(get_use_case_repository),
) -> UseCaseService:
    return UseCaseService(repository=repository)


def get_output_schema_repository(
    db: Session = Depends(get_db_session),
) -> OutputSchemaRepository:
    return SQLAlchemyOutputSchemaRepository(db)


def get_prompt_spec_repository(
    db: Session = Depends(get_db_session),
) -> PromptSpecRepository:
    return SQLAlchemyPromptSpecRepository(db)


def get_prompt_version_repository(
    db: Session = Depends(get_db_session),
) -> PromptVersionRepository:
    return SQLAlchemyPromptVersionRepository(db)


def get_model_run_repository(
    db: Session = Depends(get_db_session),
) -> ModelRunRepository:
    return SQLAlchemyModelRunRepository(db)


def get_eval_suite_repository(
    db: Session = Depends(get_db_session),
) -> EvalSuiteRepository:
    return SQLAlchemyEvalSuiteRepository(db)


def get_evaluation_run_repository(
    db: Session = Depends(get_db_session),
) -> EvaluationRunRepository:
    return SQLAlchemyEvaluationRunRepository(db)


def get_eval_result_repository(
    db: Session = Depends(get_db_session),
) -> EvalResultRepository:
    return SQLAlchemyEvalResultRepository(db)


def get_feedback_event_repository(
    db: Session = Depends(get_db_session),
) -> FeedbackEventRepository:
    return SQLAlchemyFeedbackEventRepository(db)


def get_quality_directive_repository(
    db: Session = Depends(get_db_session),
) -> QualityDirectiveRepository:
    return SQLAlchemyQualityDirectiveRepository(db)


def get_quality_input_set_repository(
    db: Session = Depends(get_db_session),
) -> QualityInputSetRepository:
    return SQLAlchemyQualityInputSetRepository(db)


def get_quality_run_repository(
    db: Session = Depends(get_db_session),
) -> QualityRunRepository:
    return SQLAlchemyQualityRunRepository(db)


def get_quality_run_case_result_repository(
    db: Session = Depends(get_db_session),
) -> QualityRunCaseResultRepository:
    return SQLAlchemyQualityRunCaseResultRepository(db)


def get_quality_optimization_run_repository(
    db: Session = Depends(get_db_session),
) -> QualityOptimizationRunRepository:
    return SQLAlchemyQualityOptimizationRunRepository(db)


def get_workspace_service(
    use_case_repository: UseCaseRepository = Depends(get_use_case_repository),
    prompt_spec_repository: PromptSpecRepository = Depends(get_prompt_spec_repository),
    prompt_version_repository: PromptVersionRepository = Depends(get_prompt_version_repository),
    model_run_repository: ModelRunRepository = Depends(get_model_run_repository),
    eval_suite_repository: EvalSuiteRepository = Depends(get_eval_suite_repository),
    evaluation_run_repository: EvaluationRunRepository = Depends(get_evaluation_run_repository),
    feedback_repository: FeedbackEventRepository = Depends(get_feedback_event_repository),
) -> WorkspaceService:
    return WorkspaceService(
        use_case_repository=use_case_repository,
        prompt_spec_repository=prompt_spec_repository,
        prompt_version_repository=prompt_version_repository,
        model_run_repository=model_run_repository,
        eval_suite_repository=eval_suite_repository,
        evaluation_run_repository=evaluation_run_repository,
        feedback_repository=feedback_repository,
    )


def get_output_schema_service(
    repository: OutputSchemaRepository = Depends(get_output_schema_repository),
) -> OutputSchemaService:
    return OutputSchemaService(repository=repository)


def get_prompt_spec_service(
    prompt_spec_repository: PromptSpecRepository = Depends(get_prompt_spec_repository),
    use_case_repository: UseCaseRepository = Depends(get_use_case_repository),
    output_schema_repository: OutputSchemaRepository = Depends(get_output_schema_repository),
) -> PromptSpecService:
    return PromptSpecService(
        prompt_spec_repository=prompt_spec_repository,
        use_case_repository=use_case_repository,
        output_schema_repository=output_schema_repository,
    )


def get_prompt_version_service(
    prompt_version_repository: PromptVersionRepository = Depends(get_prompt_version_repository),
    prompt_spec_repository: PromptSpecRepository = Depends(get_prompt_spec_repository),
    output_schema_repository: OutputSchemaRepository = Depends(get_output_schema_repository),
) -> PromptVersionService:
    return PromptVersionService(
        prompt_version_repository=prompt_version_repository,
        prompt_spec_repository=prompt_spec_repository,
        output_schema_repository=output_schema_repository,
    )


def get_settings_dependency() -> Settings:
    return get_settings()


@lru_cache(maxsize=1)
def get_observability_tracer() -> ObservabilityTracer:
    settings = get_settings()
    return ObservabilityTracer.from_settings(settings)


@lru_cache(maxsize=1)
def _build_adapter_registry(local_base_url: str | None, local_api_key: str | None) -> LLMAdapterRegistry:
    registry = LLMAdapterRegistry()
    registry.register("mock", MockLLMAdapter())
    registry.register("openai", OpenAILLMAdapter())
    registry.register("gemini", GeminiLLMAdapter())
    registry.register("bedrock", BedrockLLMAdapter())
    registry.register("ollama", OllamaLLMAdapter())
    registry.register(
        "local_gguf",
        LocalGGUFLLMAdapter(base_url=local_base_url, api_key=local_api_key),
    )
    return registry


@lru_cache(maxsize=1)
def _build_judge_registry(local_base_url: str | None, local_api_key: str | None) -> JudgeAdapterRegistry:
    registry = JudgeAdapterRegistry()
    registry.register("mock", MockJudgeAdapter())
    registry.register("openai", OpenAIJudgeAdapter())
    registry.register("gemini", GeminiJudgeAdapter())
    registry.register("bedrock", BedrockJudgeAdapter())
    registry.register("ollama", OllamaJudgeAdapter())
    registry.register(
        "local_gguf",
        LocalGGUFJudgeAdapter(base_url=local_base_url, api_key=local_api_key),
    )
    return registry


def get_adapter_registry(
    settings: Settings = Depends(get_settings_dependency),
) -> LLMAdapterRegistry:
    return _build_adapter_registry(settings.local_llm_base_url, settings.local_llm_api_key)


def get_judge_registry(
    settings: Settings = Depends(get_settings_dependency),
) -> JudgeAdapterRegistry:
    return _build_judge_registry(settings.local_llm_base_url, settings.local_llm_api_key)


def get_judge_service(
    registry: JudgeAdapterRegistry = Depends(get_judge_registry),
    settings: Settings = Depends(get_settings_dependency),
) -> JudgeService:
    return JudgeService(registry=registry, settings=settings)


def get_prompt_run_service(
    model_run_repository: ModelRunRepository = Depends(get_model_run_repository),
    prompt_version_service: PromptVersionService = Depends(get_prompt_version_service),
    adapter_registry: LLMAdapterRegistry = Depends(get_adapter_registry),
    settings: Settings = Depends(get_settings_dependency),
) -> PromptRunService:
    return PromptRunService(
        model_run_repository=model_run_repository,
        prompt_version_service=prompt_version_service,
        adapter_registry=adapter_registry,
        settings=settings,
        tracer=get_observability_tracer(),
    )


def get_feedback_service(
    feedback_repository: FeedbackEventRepository = Depends(get_feedback_event_repository),
    model_run_repository: ModelRunRepository = Depends(get_model_run_repository),
) -> FeedbackService:
    return FeedbackService(
        feedback_repository=feedback_repository,
        model_run_repository=model_run_repository,
    )


def get_eval_suite_service(
    eval_suite_repository: EvalSuiteRepository = Depends(get_eval_suite_repository),
    use_case_repository: UseCaseRepository = Depends(get_use_case_repository),
) -> EvalSuiteService:
    return EvalSuiteService(
        eval_suite_repository=eval_suite_repository,
        use_case_repository=use_case_repository,
    )


def get_quality_directive_service(
    repository: QualityDirectiveRepository = Depends(get_quality_directive_repository),
    use_case_repository: UseCaseRepository = Depends(get_use_case_repository),
) -> QualityDirectiveService:
    return QualityDirectiveService(
        quality_directive_repository=repository,
        use_case_repository=use_case_repository,
    )


def get_quality_input_set_service(
    repository: QualityInputSetRepository = Depends(get_quality_input_set_repository),
    use_case_repository: UseCaseRepository = Depends(get_use_case_repository),
) -> QualityInputSetService:
    return QualityInputSetService(
        quality_input_set_repository=repository,
        use_case_repository=use_case_repository,
    )


def get_quality_run_service(
    quality_run_repository: QualityRunRepository = Depends(get_quality_run_repository),
    quality_run_case_result_repository: QualityRunCaseResultRepository = Depends(
        get_quality_run_case_result_repository
    ),
    evaluation_run_repository: EvaluationRunRepository = Depends(get_evaluation_run_repository),
    eval_result_repository: EvalResultRepository = Depends(get_eval_result_repository),
    model_run_repository: ModelRunRepository = Depends(get_model_run_repository),
) -> QualityRunService:
    return QualityRunService(
        quality_run_repository=quality_run_repository,
        quality_run_case_result_repository=quality_run_case_result_repository,
        evaluation_run_repository=evaluation_run_repository,
        eval_result_repository=eval_result_repository,
        model_run_repository=model_run_repository,
    )


def get_quality_optimization_run_service(
    repository: QualityOptimizationRunRepository = Depends(get_quality_optimization_run_repository),
) -> QualityOptimizationRunService:
    return QualityOptimizationRunService(
        quality_optimization_run_repository=repository,
    )


def get_evaluation_service(
    eval_suite_repository: EvalSuiteRepository = Depends(get_eval_suite_repository),
    evaluation_run_repository: EvaluationRunRepository = Depends(get_evaluation_run_repository),
    eval_result_repository: EvalResultRepository = Depends(get_eval_result_repository),
    prompt_version_repository: PromptVersionRepository = Depends(get_prompt_version_repository),
    prompt_run_service: PromptRunService = Depends(get_prompt_run_service),
    judge_service: JudgeService = Depends(get_judge_service),
) -> EvaluationService:
    return EvaluationService(
        eval_suite_repository=eval_suite_repository,
        evaluation_run_repository=evaluation_run_repository,
        eval_result_repository=eval_result_repository,
        prompt_version_repository=prompt_version_repository,
        prompt_run_service=prompt_run_service,
        judge_service=judge_service,
        tracer=get_observability_tracer(),
    )


def get_generate_prompt_graph(
    use_case_repository: UseCaseRepository = Depends(get_use_case_repository),
    prompt_spec_service: PromptSpecService = Depends(get_prompt_spec_service),
    prompt_version_service: PromptVersionService = Depends(get_prompt_version_service),
    adapter_registry: LLMAdapterRegistry = Depends(get_adapter_registry),
    settings: Settings = Depends(get_settings_dependency),
) -> GeneratePromptGraph:
    return GeneratePromptGraph(
        use_case_repository=use_case_repository,
        prompt_spec_service=prompt_spec_service,
        prompt_version_service=prompt_version_service,
        adapter_registry=adapter_registry,
        settings=settings,
    )


def get_optimize_prompt_graph(
    prompt_spec_service: PromptSpecService = Depends(get_prompt_spec_service),
    prompt_version_service: PromptVersionService = Depends(get_prompt_version_service),
    evaluation_service: EvaluationService = Depends(get_evaluation_service),
    adapter_registry: LLMAdapterRegistry = Depends(get_adapter_registry),
    settings: Settings = Depends(get_settings_dependency),
) -> OptimizePromptGraph:
    return OptimizePromptGraph(
        prompt_spec_service=prompt_spec_service,
        prompt_version_service=prompt_version_service,
        evaluation_service=evaluation_service,
        adapter_registry=adapter_registry,
        settings=settings,
    )


def get_prompt_workflow_service(
    generate_prompt_graph: GeneratePromptGraph = Depends(get_generate_prompt_graph),
    optimize_prompt_graph: OptimizePromptGraph = Depends(get_optimize_prompt_graph),
) -> PromptWorkflowService:
    return PromptWorkflowService(
        generate_prompt_graph=generate_prompt_graph,
        optimize_prompt_graph=optimize_prompt_graph,
        tracer=get_observability_tracer(),
    )


def get_hitl_service(
    feedback_service: FeedbackService = Depends(get_feedback_service),
    prompt_workflow_service: PromptWorkflowService = Depends(get_prompt_workflow_service),
) -> HITLService:
    return HITLService(
        feedback_service=feedback_service,
        prompt_workflow_service=prompt_workflow_service,
    )


__all__ = [
    "get_adapter_registry",
    "get_feedback_event_repository",
    "get_feedback_service",
    "get_eval_result_repository",
    "get_eval_suite_repository",
    "get_eval_suite_service",
    "get_evaluation_run_repository",
    "get_evaluation_service",
    "get_generate_prompt_graph",
    "get_hitl_service",
    "get_judge_registry",
    "get_judge_service",
    "get_model_run_repository",
    "get_observability_tracer",
    "get_optimize_prompt_graph",
    "get_output_schema_repository",
    "get_output_schema_service",
    "get_prompt_run_service",
    "get_prompt_spec_repository",
    "get_prompt_spec_service",
    "get_prompt_workflow_service",
    "get_prompt_version_repository",
    "get_prompt_version_service",
    "get_quality_directive_repository",
    "get_quality_directive_service",
    "get_quality_input_set_repository",
    "get_quality_input_set_service",
    "get_quality_optimization_run_repository",
    "get_quality_optimization_run_service",
    "get_quality_run_case_result_repository",
    "get_quality_run_repository",
    "get_quality_run_service",
    "get_use_case_repository",
    "get_use_case_service",
    "get_workspace_service",
]
