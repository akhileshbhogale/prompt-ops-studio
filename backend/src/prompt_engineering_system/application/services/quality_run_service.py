from collections import defaultdict
from uuid import UUID

from prompt_engineering_system.application.errors import EntityNotFoundError
from prompt_engineering_system.domain.entities import QualityRun, QualityRunCaseResult
from prompt_engineering_system.domain.repositories import (
    EvalResultRepository,
    EvaluationRunRepository,
    ModelRunRepository,
    QualityRunCaseResultRepository,
    QualityRunRepository,
)


class QualityRunService:
    def __init__(
        self,
        *,
        quality_run_repository: QualityRunRepository,
        quality_run_case_result_repository: QualityRunCaseResultRepository,
        evaluation_run_repository: EvaluationRunRepository,
        eval_result_repository: EvalResultRepository,
        model_run_repository: ModelRunRepository,
    ) -> None:
        self._quality_run_repository = quality_run_repository
        self._quality_run_case_result_repository = quality_run_case_result_repository
        self._evaluation_run_repository = evaluation_run_repository
        self._eval_result_repository = eval_result_repository
        self._model_run_repository = model_run_repository

    def create_from_evaluation(
        self,
        *,
        use_case_id: UUID,
        prompt_spec_id: UUID,
        prompt_version_id: UUID,
        directive_id: UUID,
        input_set_id: UUID,
        eval_suite_id: UUID,
        evaluation_run_id: UUID,
        baseline_summary_json: dict[str, object],
        recommendation: str,
        case_lookup: list[dict[str, object]],
        metric_definitions: list[dict[str, object]],
    ) -> QualityRun:
        run = self._quality_run_repository.create(
            use_case_id=use_case_id,
            prompt_spec_id=prompt_spec_id,
            prompt_version_id=prompt_version_id,
            directive_id=directive_id,
            input_set_id=input_set_id,
            eval_suite_id=eval_suite_id,
            evaluation_run_id=evaluation_run_id,
            status="completed",
            baseline_summary_json=baseline_summary_json,
            recommendation=recommendation,
        )

        results = self._eval_result_repository.list_by_evaluation_run(evaluation_run_id)
        grouped: dict[UUID, list] = defaultdict(list)
        for item in results:
            grouped[item.run_id].append(item)

        metric_map: dict[str, dict[str, object]] = {
            str(item.get("key") or item.get("name") or ""): item for item in metric_definitions
        }

        for model_run_id, metric_items in grouped.items():
            model_run = self._model_run_repository.get_by_id(model_run_id)
            if model_run is None:
                continue
            matched_case = next(
                (case for case in case_lookup if case.get("inputs") == model_run.input_payload_json),
                {},
            )
            case_id = str(matched_case.get("id", str(model_run_id)))
            scenario_type = str(matched_case.get("scenario_type", "normal"))
            metrics_json: list[dict[str, object]] = []
            failure_modes: set[str] = set()
            for metric_item in metric_items:
                definition = metric_map.get(metric_item.metric_name, {})
                threshold = float(definition.get("threshold", 0.0))
                weight = float(definition.get("weight", 0.0))
                evidence = [str(tag) for tag in (metric_item.failure_tags or [])]
                failure_modes.update(evidence)
                metrics_json.append(
                    {
                        "key": metric_item.metric_name,
                        "type": str(definition.get("type", "deterministic")),
                        "score": float(metric_item.score),
                        "threshold": threshold,
                        "weight": weight,
                        "pass_flag": float(metric_item.score) >= threshold,
                        "evidence": evidence,
                    }
                )
            self._quality_run_case_result_repository.create(
                quality_run_id=run.id,
                model_run_id=model_run_id,
                case_id=case_id,
                scenario_type=scenario_type,
                input_payload_json=model_run.input_payload_json,
                output_text=model_run.output_text,
                metrics_json=metrics_json,
                failure_modes_json=sorted(failure_modes),
            )
        return run

    def get_quality_run(self, quality_run_id: UUID) -> QualityRun | None:
        return self._quality_run_repository.get_by_id(quality_run_id)

    def get_quality_run_report(
        self,
        quality_run_id: UUID,
    ) -> tuple[QualityRun, list[QualityRunCaseResult]]:
        run = self._quality_run_repository.get_by_id(quality_run_id)
        if run is None:
            raise EntityNotFoundError("Quality run not found")
        cases = self._quality_run_case_result_repository.list_by_quality_run(quality_run_id)
        return run, cases

