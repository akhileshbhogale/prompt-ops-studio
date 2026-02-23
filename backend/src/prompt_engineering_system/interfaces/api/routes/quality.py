from collections import defaultdict
from datetime import datetime, timezone
import json
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from prompt_engineering_system.application.errors import (
    EntityNotFoundError,
    ExternalServiceError,
    ValidationError,
)
from prompt_engineering_system.application.services.eval_suite_service import EvalSuiteService
from prompt_engineering_system.application.services.evaluation_service import EvaluationService
from prompt_engineering_system.application.services.feedback_service import FeedbackService
from prompt_engineering_system.application.services.hitl_service import HITLService
from prompt_engineering_system.application.services.prompt_run_service import PromptRunService
from prompt_engineering_system.application.services.prompt_version_service import PromptVersionService
from prompt_engineering_system.application.services.prompt_workflow_service import PromptWorkflowService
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
from prompt_engineering_system.interfaces.api.deps import (
    get_eval_suite_service,
    get_evaluation_service,
    get_feedback_service,
    get_hitl_service,
    get_prompt_run_service,
    get_prompt_version_service,
    get_prompt_workflow_service,
    get_quality_directive_service,
    get_quality_input_set_service,
    get_quality_optimization_run_service,
    get_quality_run_service,
)
from prompt_engineering_system.interfaces.api.schemas.quality import (
    CandidateEvaluationResponse,
    CandidateResponse,
    CaseMetricResultResponse,
    CaseResultResponse,
    CreateQualityDirectiveRequest,
    CreateQualityInputSetRequest,
    CreateQualityRunRequest,
    OptimizeQualityRunRequest,
    OptimizeQualityRunResponse,
    PromoteQualityRunRequest,
    PromoteQualityRunResponse,
    QualityDirectiveResponse,
    QualityInputSetResponse,
    QualityRunReportResponse,
    QualityRunSummaryResponse,
    SubmitQualityReviewsRequest,
    SubmitQualityReviewsResponse,
)

router = APIRouter(prefix="/quality", tags=["quality"])


def _payload_key(payload: dict[str, object]) -> str:
    return json.dumps(payload, sort_keys=True, default=str)


def _metrics_to_eval_metric_defs(metrics: list[dict[str, object]]) -> list[dict[str, object]]:
    metric_defs: list[dict[str, object]] = []
    for metric in metrics:
        config = metric.get("config")
        config_json = config if isinstance(config, dict) else {}
        metric_defs.append(
            {
                "name": metric["key"],
                "type": metric["type"],
                **config_json,
            }
        )
    return metric_defs


def _input_cases_to_eval_cases(inputs: list[dict[str, object]]) -> list[dict[str, object]]:
    cases: list[dict[str, object]] = []
    for item in inputs:
        expected_behavior = item.get("expected_behavior")
        if not isinstance(expected_behavior, dict):
            expected_behavior = {}
        cases.append(
            {
                "id": item["id"],
                "scenario_type": item["scenario_type"],
                "label": item["label"],
                "inputs": item["input_payload"],
                "expected_output": expected_behavior,
            }
        )
    return cases


def _compute_quality_summary(
    *,
    by_metric: dict[str, float],
    metrics: list[dict[str, object]],
    scenario_breakdown: dict[str, float],
) -> tuple[dict[str, object], str]:
    hard_gate_failures: list[str] = []
    weighted_numerator = 0.0
    weighted_denominator = 0.0

    for metric in metrics:
        key = str(metric.get("key", ""))
        threshold = float(metric.get("threshold", 0.0))
        weight = float(metric.get("weight", 0.0))
        hard_gate = bool(metric.get("hard_gate", False))
        score = float(by_metric.get(key, 0.0))
        if hard_gate and score < threshold:
            hard_gate_failures.append(key)
        if not hard_gate and weight > 0:
            weighted_numerator += score * weight
            weighted_denominator += weight

    weighted_score = (
        round(weighted_numerator / weighted_denominator, 6)
        if weighted_denominator > 0
        else 0.0
    )
    gate_pass = len(hard_gate_failures) == 0

    summary = {
        "gate_pass": gate_pass,
        "weighted_score": weighted_score,
        "scenario_breakdown": scenario_breakdown,
        "hard_gate_failures": hard_gate_failures,
    }

    if gate_pass and weighted_score >= 0.8:
        recommendation = "promote"
    elif weighted_score < 0.7 or hard_gate_failures:
        recommendation = "review_required"
    else:
        recommendation = "revise"

    return summary, recommendation


@router.post("/directives", response_model=QualityDirectiveResponse, status_code=status.HTTP_201_CREATED)
def create_quality_directive(
    payload: CreateQualityDirectiveRequest,
    quality_directive_service: QualityDirectiveService = Depends(get_quality_directive_service),
) -> QualityDirectiveResponse:
    try:
        created = quality_directive_service.create_directive(
            use_case_id=payload.use_case_id,
            name=payload.name,
            version=1,
            metrics_json=[metric.model_dump() for metric in payload.metrics],
            decision_policy_json=payload.decision_policy.model_dump(),
            judge_config_json=payload.judge_config,
            optimization_strategy_map_json=payload.optimization_strategy_map,
        )
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return QualityDirectiveResponse(
        directive_id=created.id,
        use_case_id=created.use_case_id,
        name=created.name,
        version=created.version,
        metrics=created.metrics_json,
        decision_policy=created.decision_policy_json,
        judge_config=created.judge_config_json,
        optimization_strategy_map=created.optimization_strategy_map_json,
        created_at=created.created_at,
    )


@router.get("/directives", response_model=list[QualityDirectiveResponse])
def list_quality_directives(
    use_case_id: UUID = Query(...),
    quality_directive_service: QualityDirectiveService = Depends(get_quality_directive_service),
) -> list[QualityDirectiveResponse]:
    directives = quality_directive_service.list_directives(use_case_id)
    return [
        QualityDirectiveResponse(
            directive_id=item.id,
            use_case_id=item.use_case_id,
            name=item.name,
            version=item.version,
            metrics=item.metrics_json,
            decision_policy=item.decision_policy_json,
            judge_config=item.judge_config_json,
            optimization_strategy_map=item.optimization_strategy_map_json,
            created_at=item.created_at,
        )
        for item in directives
    ]


@router.post("/input-sets", response_model=QualityInputSetResponse, status_code=status.HTTP_201_CREATED)
def create_quality_input_set(
    payload: CreateQualityInputSetRequest,
    quality_input_set_service: QualityInputSetService = Depends(get_quality_input_set_service),
) -> QualityInputSetResponse:
    try:
        created = quality_input_set_service.create_input_set(
            use_case_id=payload.use_case_id,
            name=payload.name,
            version=1,
            inputs_json=[item.model_dump() for item in payload.inputs],
        )
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return QualityInputSetResponse(
        input_set_id=created.id,
        use_case_id=created.use_case_id,
        name=created.name,
        inputs=payload.inputs,
        case_count=len(payload.inputs),
        created_at=created.created_at,
    )


@router.get("/input-sets", response_model=list[QualityInputSetResponse])
def list_quality_input_sets(
    use_case_id: UUID = Query(...),
    quality_input_set_service: QualityInputSetService = Depends(get_quality_input_set_service),
) -> list[QualityInputSetResponse]:
    input_sets = quality_input_set_service.list_input_sets(use_case_id)
    return [
        QualityInputSetResponse(
            input_set_id=item.id,
            use_case_id=item.use_case_id,
            name=item.name,
            inputs=item.inputs_json,
            case_count=len(item.inputs_json),
            created_at=item.created_at,
        )
        for item in input_sets
    ]


@router.post("/runs", response_model=QualityRunSummaryResponse, status_code=status.HTTP_201_CREATED)
def create_quality_run(
    payload: CreateQualityRunRequest,
    eval_suite_service: EvalSuiteService = Depends(get_eval_suite_service),
    quality_directive_service: QualityDirectiveService = Depends(get_quality_directive_service),
    quality_input_set_service: QualityInputSetService = Depends(get_quality_input_set_service),
    evaluation_service: EvaluationService = Depends(get_evaluation_service),
    quality_run_service: QualityRunService = Depends(get_quality_run_service),
    prompt_run_service: PromptRunService = Depends(get_prompt_run_service),
) -> QualityRunSummaryResponse:
    directive = quality_directive_service.get_directive(payload.directive_id)
    if directive is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Directive not found")

    input_set = quality_input_set_service.get_input_set(payload.input_set_id)
    if input_set is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Input set not found")
    if directive.use_case_id != input_set.use_case_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Directive and input set must belong to same use case")

    merged_metric_defs = _metrics_to_eval_metric_defs(directive.metrics_json)
    merged_cases = _input_cases_to_eval_cases(input_set.inputs_json)
    merged_marker = {
        "resource_type": "quality_run_merged",
        "directive_id": str(directive.id),
        "input_set_id": str(input_set.id),
        "decision_policy": directive.decision_policy_json,
        "judge_config": directive.judge_config_json,
        "optimization_strategy_map": directive.optimization_strategy_map_json,
    }
    merged_suite = eval_suite_service.create_eval_suite(
        use_case_id=directive.use_case_id,
        name=f"quality-run-{directive.name}-{input_set.name}",
        dataset_ref=f"quality_run://{directive.id}/{input_set.id}",
        cases_json=merged_cases,
        metric_defs_json=merged_metric_defs,
        judge_config_json=merged_marker,
    )

    try:
        run = evaluation_service.run_evaluation(
            eval_suite_id=merged_suite.id,
            prompt_version_id=payload.prompt_version_id,
            model_provider=payload.runtime.model_provider,
            model_name=payload.runtime.model_name,
            params_json=payload.runtime.params_json,
        )
    except (EntityNotFoundError, ValidationError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except ExternalServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    results = evaluation_service.list_results(run.id)
    by_metric = run.summary_json.get("by_metric", {})
    if not isinstance(by_metric, dict):
        by_metric = {}
    case_by_payload_key = {
        _payload_key(case.get("inputs", {})): str(case.get("scenario_type", "normal"))
        for case in merged_cases
        if isinstance(case.get("inputs"), dict)
    }
    scenario_score_agg: dict[str, list[float]] = defaultdict(list)
    for result in results:
        scenario = "normal"
        model_run = prompt_run_service.get_model_run(result.run_id)
        if model_run is not None:
            scenario = case_by_payload_key.get(_payload_key(model_run.input_payload_json), "normal")
        scenario_score_agg[scenario].append(float(result.score))
    scenario_breakdown = {
        key: round(sum(values) / len(values), 6)
        for key, values in scenario_score_agg.items()
        if values
    }
    summary, recommendation = _compute_quality_summary(
        by_metric={str(k): float(v) for k, v in by_metric.items()},
        metrics=directive.metrics_json,
        scenario_breakdown=scenario_breakdown,
    )

    persisted = quality_run_service.create_from_evaluation(
        use_case_id=directive.use_case_id,
        prompt_spec_id=payload.prompt_spec_id,
        prompt_version_id=payload.prompt_version_id,
        directive_id=directive.id,
        input_set_id=input_set.id,
        eval_suite_id=merged_suite.id,
        evaluation_run_id=run.id,
        baseline_summary_json=summary,
        recommendation=recommendation,
        case_lookup=merged_cases,
        metric_definitions=directive.metrics_json,
    )

    return QualityRunSummaryResponse(
        quality_run_id=persisted.id,
        status=persisted.status,
        baseline_summary=summary,
        recommendation=recommendation,
    )


@router.get("/runs/{quality_run_id}", response_model=QualityRunReportResponse)
def get_quality_run_report(
    quality_run_id: UUID,
    quality_run_service: QualityRunService = Depends(get_quality_run_service),
) -> QualityRunReportResponse:
    try:
        run, stored_cases = quality_run_service.get_quality_run_report(quality_run_id)
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    case_results = [
        CaseResultResponse(
            case_id=item.case_id,
            scenario_type=item.scenario_type,
            input_payload=item.input_payload_json,
            output_text=item.output_text,
            metrics=[
                CaseMetricResultResponse(
                    key=str(metric.get("key", "")),
                    type=str(metric.get("type", "deterministic")),
                    score=float(metric.get("score", 0.0)),
                    threshold=float(metric.get("threshold", 0.0)),
                    weight=float(metric.get("weight", 0.0)),
                    pass_flag=bool(metric.get("pass_flag", False)),
                    evidence=[str(tag) for tag in metric.get("evidence", [])]
                    if isinstance(metric.get("evidence"), list)
                    else [],
                )
                for metric in item.metrics_json
            ],
            failure_modes=item.failure_modes_json,
        )
        for item in stored_cases
    ]

    return QualityRunReportResponse(
        quality_run_id=run.id,
        prompt_version_id=run.prompt_version_id,
        directive_id=run.directive_id,
        input_set_id=run.input_set_id,
        baseline_summary=run.baseline_summary_json,
        case_results=case_results,
        recommendation=run.recommendation,
    )


@router.post("/runs/{quality_run_id}/reviews", response_model=SubmitQualityReviewsResponse)
def submit_quality_reviews(
    quality_run_id: UUID,
    payload: SubmitQualityReviewsRequest,
    feedback_service: FeedbackService = Depends(get_feedback_service),
    quality_run_service: QualityRunService = Depends(get_quality_run_service),
) -> SubmitQualityReviewsResponse:
    try:
        _run, cases = quality_run_service.get_quality_run_report(quality_run_id)
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    case_to_run_id = {item.case_id: item.model_run_id for item in cases}

    created_ids: list[UUID] = []
    for review in payload.reviews:
        resolved_run_id = review.run_id
        if resolved_run_id is None and review.case_id is not None:
            resolved_run_id = case_to_run_id.get(review.case_id)
            if resolved_run_id is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Unknown case_id: {review.case_id}",
                )
        try:
            item = feedback_service.create_feedback(
                run_id=resolved_run_id,
                user_id="reviewer-ui",
                rating=review.rating,
                edit_distance=None,
                correction_text=review.correction_text,
                decision=review.decision,
                context_json={
                    "quality_run_id": str(quality_run_id),
                    "case_id": review.case_id,
                    "failure_tags": review.failure_tags,
                    "notes": review.notes,
                },
            )
        except (EntityNotFoundError, ValidationError) as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
        created_ids.append(item.id)
    return SubmitQualityReviewsResponse(saved_count=len(created_ids), feedback_ids=created_ids)


@router.post("/runs/{quality_run_id}/optimize", response_model=OptimizeQualityRunResponse)
def optimize_quality_run(
    quality_run_id: UUID,
    payload: OptimizeQualityRunRequest,
    quality_run_service: QualityRunService = Depends(get_quality_run_service),
    evaluation_service: EvaluationService = Depends(get_evaluation_service),
    eval_suite_service: EvalSuiteService = Depends(get_eval_suite_service),
    prompt_version_service: PromptVersionService = Depends(get_prompt_version_service),
    prompt_workflow_service: PromptWorkflowService = Depends(get_prompt_workflow_service),
    hitl_service: HITLService = Depends(get_hitl_service),
    quality_optimization_run_service: QualityOptimizationRunService = Depends(
        get_quality_optimization_run_service
    ),
) -> OptimizeQualityRunResponse:
    quality_run = quality_run_service.get_quality_run(quality_run_id)
    if quality_run is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quality run not found")
    if quality_run.evaluation_run_id is None or quality_run.eval_suite_id is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quality run is missing evaluation references")
    run = evaluation_service.get_evaluation_run(quality_run.evaluation_run_id)
    if run is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Linked evaluation run not found")
    suite = eval_suite_service.get_eval_suite(quality_run.eval_suite_id)
    if suite is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Associated eval suite not found")
    prompt_version = prompt_version_service.get_prompt_version(run.prompt_version_id)
    if prompt_version is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prompt version not found")

    _stored_run, stored_cases = quality_run_service.get_quality_run_report(quality_run_id)
    failure_mode_counts: dict[str, int] = defaultdict(int)
    for item in stored_cases:
        for tag in item.failure_modes_json:
            failure_mode_counts[str(tag)] += 1
    top_failure_modes = sorted(
        failure_mode_counts.items(),
        key=lambda pair: pair[1],
        reverse=True,
    )[:3]
    strategy_map = suite.judge_config_json.get("optimization_strategy_map", {})
    if not isinstance(strategy_map, dict):
        strategy_map = {}
    applied_strategies = [
        {
            "failure_mode": mode,
            "strategies": strategy_map.get(mode, ["targeted_rewrite"]),
        }
        for mode, _count in top_failure_modes
    ]

    try:
        if payload.feedback_priority == "high":
            result = hitl_service.optimize_from_feedback(
                prompt_spec_id=prompt_version.prompt_spec_id,
                eval_suite_id=run.eval_suite_id,
                candidate_count=payload.candidate_count,
                model_provider=payload.runtime_override.model_provider,
                model_name=payload.runtime_override.model_name,
                params_json=payload.runtime_override.params_json,
            )
        else:
            result = prompt_workflow_service.optimize_prompt(
                prompt_spec_id=prompt_version.prompt_spec_id,
                eval_suite_id=run.eval_suite_id,
                base_prompt_version_id=run.prompt_version_id,
                candidate_count=payload.candidate_count,
                min_overall_score=0.8,
                model_provider=payload.runtime_override.model_provider,
                model_name=payload.runtime_override.model_name,
                params_json=payload.runtime_override.params_json,
            )
    except (EntityNotFoundError, ValidationError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except ExternalServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    candidates: list[CandidateResponse] = []
    for candidate_id_str, score in result.get("candidate_scores", {}).items():
        candidate_id = UUID(candidate_id_str)
        candidate_version = prompt_version_service.get_prompt_version(candidate_id)
        if candidate_version is None:
            continue
        mutation_metadata = candidate_version.mutation_metadata or {}
        delta_summary = []
        mutation_note = mutation_metadata.get("mutation_note")
        strategy = mutation_metadata.get("strategy")
        if isinstance(mutation_note, str) and mutation_note:
            delta_summary.append(mutation_note)
        if isinstance(strategy, str) and strategy:
            delta_summary.append(strategy)
        if not delta_summary:
            delta_summary = ["Targeted mutation applied"]

        candidates.append(
            CandidateResponse(
                prompt_version_id=candidate_version.id,
                origin=str(mutation_metadata.get("source", "optimized")),
                parent_version_id=candidate_version.parent_version_id,
                delta_summary=delta_summary,
                evaluation=CandidateEvaluationResponse(
                    weighted_score=float(score),
                    gate_pass=float(score) >= 0.8,
                ),
            )
        )

    best_candidate_id = UUID(str(result["best_prompt_version_id"]))
    recommendation = "promote_candidate" if bool(result.get("promoted", False)) else "revise_candidate"
    optimization_run = quality_optimization_run_service.create_optimization_run(
        quality_run_id=quality_run.id,
        source_prompt_version_id=run.prompt_version_id,
        best_candidate_prompt_version_id=best_candidate_id,
        candidate_scores_json={
            str(candidate_id): float(score)
            for candidate_id, score in result.get("candidate_scores", {}).items()
        },
        applied_strategies_json=applied_strategies,
        feedback_priority=payload.feedback_priority,
        recommendation=recommendation,
    )
    return OptimizeQualityRunResponse(
        optimization_run_id=optimization_run.id,
        applied_strategies=applied_strategies,
        candidates=candidates,
        best_candidate_prompt_version_id=best_candidate_id,
        recommendation=recommendation,
    )


@router.post("/runs/{quality_run_id}/promote", response_model=PromoteQualityRunResponse)
def promote_quality_run_candidate(
    quality_run_id: UUID,
    payload: PromoteQualityRunRequest,
    prompt_version_service: PromptVersionService = Depends(get_prompt_version_service),
) -> PromoteQualityRunResponse:
    try:
        updated = prompt_version_service.update_prompt_version_status(
            prompt_version_id=payload.prompt_version_id,
            status="promoted",
        )
    except (EntityNotFoundError, ValidationError) as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return PromoteQualityRunResponse(
        promoted_prompt_version_id=updated.id,
        status=updated.status,
        promoted_at=datetime.now(timezone.utc),
    )
