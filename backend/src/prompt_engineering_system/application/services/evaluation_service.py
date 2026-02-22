from collections import defaultdict
from uuid import UUID

from prompt_engineering_system.application.errors import EntityNotFoundError, ValidationError
from prompt_engineering_system.application.services.judge_service import JudgeService
from prompt_engineering_system.application.services.prompt_run_service import PromptRunService
from prompt_engineering_system.domain.entities import EvalResult, EvaluationRun
from prompt_engineering_system.domain.repositories import (
    EvalResultRepository,
    EvalSuiteRepository,
    EvaluationRunRepository,
    PromptVersionRepository,
)
from prompt_engineering_system.infrastructure.observability import ObservabilityTracer


class EvaluationService:
    def __init__(
        self,
        *,
        eval_suite_repository: EvalSuiteRepository,
        evaluation_run_repository: EvaluationRunRepository,
        eval_result_repository: EvalResultRepository,
        prompt_version_repository: PromptVersionRepository,
        prompt_run_service: PromptRunService,
        judge_service: JudgeService,
        tracer: ObservabilityTracer | None = None,
    ) -> None:
        self._eval_suite_repository = eval_suite_repository
        self._evaluation_run_repository = evaluation_run_repository
        self._eval_result_repository = eval_result_repository
        self._prompt_version_repository = prompt_version_repository
        self._prompt_run_service = prompt_run_service
        self._judge_service = judge_service
        self._tracer = tracer

    def run_evaluation(
        self,
        *,
        eval_suite_id: UUID,
        prompt_version_id: UUID,
        model_provider: str | None,
        model_name: str | None,
        params_json: dict[str, object] | None,
    ) -> EvaluationRun:
        suite = self._eval_suite_repository.get_by_id(eval_suite_id)
        if suite is None:
            raise EntityNotFoundError("Eval suite not found")
        if self._prompt_version_repository.get_by_id(prompt_version_id) is None:
            raise EntityNotFoundError("Prompt version not found")
        if not suite.cases_json:
            raise ValidationError("Eval suite has no cases")

        evaluation_run = self._evaluation_run_repository.create(
            eval_suite_id=eval_suite_id,
            prompt_version_id=prompt_version_id,
            status="running",
            summary_json={},
        )
        self._record_trace(
            name="evaluation.run",
            input_payload={
                "evaluation_run_id": str(evaluation_run.id),
                "eval_suite_id": str(eval_suite_id),
                "prompt_version_id": str(prompt_version_id),
                "model_provider": model_provider,
                "model_name": model_name,
            },
            output_payload=None,
            metadata={"status": "started"},
        )

        recorded_results: list[EvalResult] = []
        metric_defs = suite.metric_defs_json if suite.metric_defs_json else [{"name": "contains"}]

        for case in suite.cases_json:
            inputs = case.get("inputs")
            if not isinstance(inputs, dict):
                raise ValidationError("Each eval case must include an inputs object")
            run = self._prompt_run_service.execute_prompt_run(
                prompt_version_id=prompt_version_id,
                inputs=inputs,
                model_provider=model_provider,
                model_name=model_name,
                params_json=params_json or {},
            )
            output_text = run.output_text or ""
            expected_output = case.get("expected_output")

            for metric_def in metric_defs:
                metric_name = str(metric_def.get("name", "contains"))
                score, failures, confidence, judge_trace = self._score_metric(
                    metric_name=metric_name,
                    output_text=output_text,
                    expected_output=expected_output,
                    metric_def=metric_def,
                )
                result = self._eval_result_repository.create(
                    run_id=run.id,
                    evaluation_run_id=evaluation_run.id,
                    metric_name=metric_name,
                    score=score,
                    confidence=confidence,
                    failure_tags=failures,
                    judge_trace_json=judge_trace,
                )
                recorded_results.append(result)

        summary = self._build_summary(recorded_results)
        try:
            updated = self._evaluation_run_repository.update_summary(
                evaluation_run_id=evaluation_run.id,
                status="completed",
                summary_json=summary,
            )
        except Exception as exc:  # noqa: BLE001
            self._record_trace(
                name="evaluation.run",
                input_payload={"evaluation_run_id": str(evaluation_run.id)},
                output_payload=None,
                metadata={"status": "error"},
                level="ERROR",
                status_message=str(exc),
            )
            raise
        if updated is None:
            raise EntityNotFoundError("Evaluation run not found after update")
        self._record_trace(
            name="evaluation.run",
            input_payload={"evaluation_run_id": str(evaluation_run.id)},
            output_payload={
                "summary": summary,
                "result_count": len(recorded_results),
            },
            metadata={"status": "completed"},
        )
        return updated

    def get_evaluation_run(self, evaluation_run_id: UUID) -> EvaluationRun | None:
        return self._evaluation_run_repository.get_by_id(evaluation_run_id)

    def list_results(self, evaluation_run_id: UUID) -> list[EvalResult]:
        return self._eval_result_repository.list_by_evaluation_run(evaluation_run_id)

    def _score_metric(
        self,
        *,
        metric_name: str,
        output_text: str,
        expected_output: object,
        metric_def: dict[str, object],
    ) -> tuple[float, list[str], float | None, dict[str, object]]:
        metric_type = str(metric_def.get("type", "deterministic"))
        if metric_type == "llm_judge" or metric_name.startswith("judge_"):
            rubric = str(metric_def.get("rubric", metric_name))
            judge_result = self._judge_service.evaluate(
                rubric=rubric,
                input_payload={
                    "output_text": output_text,
                    "expected_output": expected_output,
                    "metric_def": metric_def,
                },
            )
            return (
                judge_result.score,
                judge_result.failure_tags,
                judge_result.confidence,
                {
                    "type": "llm_judge",
                    "rubric": rubric,
                    "reason": judge_result.reason,
                    "raw_response": judge_result.raw_response,
                },
            )

        normalized_output = output_text.lower()
        if metric_name == "exact_match":
            expected = str(expected_output or "")
            score = 1.0 if output_text.strip() == expected.strip() else 0.0
            return score, [] if score == 1.0 else ["exact_mismatch"], None, {}

        if metric_name == "length_at_least":
            threshold = int(metric_def.get("min_chars", 1))
            score = 1.0 if len(output_text) >= threshold else 0.0
            return score, [] if score == 1.0 else ["too_short"], None, {}

        # default: contains
        terms_raw = metric_def.get("terms")
        if isinstance(terms_raw, list) and terms_raw:
            terms = [str(term).lower() for term in terms_raw]
        else:
            terms = [str(expected_output).lower()] if expected_output else []
        if not terms:
            return 0.0, ["no_terms"], None, {}
        matched = sum(1 for term in terms if term in normalized_output)
        score = matched / len(terms)
        failures = [] if score == 1.0 else ["missing_terms"]
        return score, failures, None, {}

    @staticmethod
    def _build_summary(results: list[EvalResult]) -> dict[str, object]:
        if not results:
            return {"total_results": 0, "overall_score": 0.0, "by_metric": {}}
        grouped: dict[str, list[float]] = defaultdict(list)
        for item in results:
            grouped[item.metric_name].append(item.score)
        by_metric = {
            metric: round(sum(scores) / len(scores), 6)
            for metric, scores in grouped.items()
        }
        overall = round(sum(item.score for item in results) / len(results), 6)
        return {
            "total_results": len(results),
            "overall_score": overall,
            "by_metric": by_metric,
        }

    def _record_trace(
        self,
        *,
        name: str,
        input_payload: dict[str, object],
        output_payload: dict[str, object] | None,
        metadata: dict[str, object],
        level: str = "DEFAULT",
        status_message: str | None = None,
    ) -> None:
        if self._tracer is None:
            return
        self._tracer.record(
            name=name,
            input_payload=input_payload,
            output_payload=output_payload,
            metadata=metadata,
            level=level,
            status_message=status_message,
        )
