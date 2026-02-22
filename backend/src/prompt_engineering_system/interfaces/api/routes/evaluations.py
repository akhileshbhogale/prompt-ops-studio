from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from prompt_engineering_system.application.errors import (
    EntityNotFoundError,
    ExternalServiceError,
    ValidationError,
)
from prompt_engineering_system.application.services.evaluation_service import EvaluationService
from prompt_engineering_system.interfaces.api.deps import get_evaluation_service
from prompt_engineering_system.interfaces.api.schemas.evaluation import (
    EvalResultResponse,
    EvaluationRunResponse,
    RunEvaluationRequest,
)

router = APIRouter(prefix="/evaluations", tags=["evaluations"])


@router.post("/run", response_model=EvaluationRunResponse, status_code=status.HTTP_201_CREATED)
def run_evaluation(
    payload: RunEvaluationRequest,
    service: EvaluationService = Depends(get_evaluation_service),
) -> EvaluationRunResponse:
    try:
        run = service.run_evaluation(
            eval_suite_id=payload.eval_suite_id,
            prompt_version_id=payload.prompt_version_id,
            model_provider=payload.model_provider,
            model_name=payload.model_name,
            params_json=payload.params_json,
        )
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except ExternalServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    return EvaluationRunResponse.model_validate(run)


@router.get("/{evaluation_run_id}", response_model=EvaluationRunResponse)
def get_evaluation_run(
    evaluation_run_id: UUID,
    service: EvaluationService = Depends(get_evaluation_service),
) -> EvaluationRunResponse:
    run = service.get_evaluation_run(evaluation_run_id)
    if run is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Evaluation run not found",
        )
    return EvaluationRunResponse.model_validate(run)


@router.get("/{evaluation_run_id}/results", response_model=list[EvalResultResponse])
def list_evaluation_results(
    evaluation_run_id: UUID,
    service: EvaluationService = Depends(get_evaluation_service),
) -> list[EvalResultResponse]:
    results = service.list_results(evaluation_run_id)
    return [EvalResultResponse.model_validate(item) for item in results]
