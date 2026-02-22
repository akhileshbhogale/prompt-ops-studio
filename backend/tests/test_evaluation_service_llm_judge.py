from datetime import UTC, datetime
from uuid import uuid4

from prompt_engineering_system.application.services.evaluation_service import EvaluationService
from prompt_engineering_system.domain.entities import (
    EvalResult,
    EvalSuite,
    EvaluationRun,
    ModelRun,
    PromptVersion,
)


class FakeEvalSuiteRepository:
    def __init__(self, suite: EvalSuite) -> None:
        self._suite = suite

    def get_by_id(self, eval_suite_id):  # type: ignore[no-untyped-def]
        return self._suite


class FakeEvaluationRunRepository:
    def __init__(self) -> None:
        self._run = EvaluationRun(
            id=uuid4(),
            eval_suite_id=uuid4(),
            prompt_version_id=uuid4(),
            status="running",
            summary_json={},
            created_at=datetime.now(UTC),
        )

    def create(self, **kwargs):  # type: ignore[no-untyped-def]
        self._run = EvaluationRun(
            id=self._run.id,
            eval_suite_id=kwargs["eval_suite_id"],
            prompt_version_id=kwargs["prompt_version_id"],
            status=kwargs["status"],
            summary_json=kwargs["summary_json"],
            created_at=self._run.created_at,
        )
        return self._run

    def update_summary(self, **kwargs):  # type: ignore[no-untyped-def]
        self._run = EvaluationRun(
            id=self._run.id,
            eval_suite_id=self._run.eval_suite_id,
            prompt_version_id=self._run.prompt_version_id,
            status=kwargs["status"],
            summary_json=kwargs["summary_json"],
            created_at=self._run.created_at,
        )
        return self._run

    def get_by_id(self, evaluation_run_id):  # type: ignore[no-untyped-def]
        return self._run

    def list_by_eval_suite(self, eval_suite_id):  # type: ignore[no-untyped-def]
        return [self._run]


class FakeEvalResultRepository:
    def __init__(self) -> None:
        self.items: list[EvalResult] = []

    def create(self, **kwargs):  # type: ignore[no-untyped-def]
        item = EvalResult(
            id=uuid4(),
            run_id=kwargs["run_id"],
            evaluation_run_id=kwargs["evaluation_run_id"],
            metric_name=kwargs["metric_name"],
            score=kwargs["score"],
            confidence=kwargs["confidence"],
            failure_tags=kwargs["failure_tags"],
            judge_trace_json=kwargs["judge_trace_json"],
            created_at=datetime.now(UTC),
        )
        self.items.append(item)
        return item

    def list_by_evaluation_run(self, evaluation_run_id):  # type: ignore[no-untyped-def]
        return self.items


class FakePromptVersionRepository:
    def __init__(self, prompt_version: PromptVersion) -> None:
        self._prompt_version = prompt_version

    def get_by_id(self, prompt_version_id):  # type: ignore[no-untyped-def]
        return self._prompt_version


class FakePromptRunService:
    def execute_prompt_run(self, **kwargs):  # type: ignore[no-untyped-def]
        return ModelRun(
            id=uuid4(),
            prompt_version_id=kwargs["prompt_version_id"],
            model_provider="mock",
            model_name="mock-echo",
            params_json={},
            input_payload_json=kwargs.get("inputs", {}),
            input_hash="hash",
            output_text="This response clearly includes rag details.",
            tokens_in=20,
            tokens_out=25,
            latency_ms=5,
            cost_usd=0.0,
            created_at=datetime.now(UTC),
        )


class FakeJudgeResult:
    score = 0.85
    confidence = 0.9
    reason = "Good alignment with rubric"
    failure_tags: list[str] = []
    raw_response = {"mock": True}


class FakeJudgeService:
    def evaluate(self, **kwargs):  # type: ignore[no-untyped-def]
        return FakeJudgeResult()


def test_evaluation_service_llm_judge_metric() -> None:
    use_case_id = uuid4()
    prompt_spec_id = uuid4()
    prompt_version_id = uuid4()
    suite = EvalSuite(
        id=uuid4(),
        use_case_id=use_case_id,
        name="llm-judge-suite",
        dataset_ref="inline",
        cases_json=[{"inputs": {"user_input": "RAG overview"}, "expected_output": "rag"}],
        metric_defs_json=[
            {"name": "judge_quality_v1", "type": "llm_judge", "rubric": "quality_v1"}
        ],
        judge_config_json={},
        created_at=datetime.now(UTC),
    )
    prompt_version = PromptVersion(
        id=prompt_version_id,
        prompt_spec_id=prompt_spec_id,
        semantic_version="1.0.0",
        text_template="Explain {{user_input}}",
        variables=["user_input"],
        parent_version_id=None,
        mutation_metadata={},
        status="draft",
        created_at=datetime.now(UTC),
    )

    eval_result_repo = FakeEvalResultRepository()
    service = EvaluationService(
        eval_suite_repository=FakeEvalSuiteRepository(suite),
        evaluation_run_repository=FakeEvaluationRunRepository(),
        eval_result_repository=eval_result_repo,
        prompt_version_repository=FakePromptVersionRepository(prompt_version),
        prompt_run_service=FakePromptRunService(),
        judge_service=FakeJudgeService(),
    )

    run = service.run_evaluation(
        eval_suite_id=suite.id,
        prompt_version_id=prompt_version_id,
        model_provider="mock",
        model_name="mock-echo",
        params_json={},
    )

    assert run.status == "completed"
    assert run.summary_json["overall_score"] == 0.85
    assert len(eval_result_repo.items) == 1
    result = eval_result_repo.items[0]
    assert result.confidence == 0.9
    assert result.judge_trace_json["type"] == "llm_judge"
