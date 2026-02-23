from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from prompt_engineering_system.application.errors import (
    EntityNotFoundError,
    ExternalServiceError,
    ValidationError,
)
from prompt_engineering_system.application.services.hitl_service import HITLService
from prompt_engineering_system.interfaces.api.deps import get_hitl_service
from prompt_engineering_system.interfaces.api.routes._deprecation import set_deprecation_headers
from prompt_engineering_system.interfaces.api.schemas.feedback import (
    OptimizeFromFeedbackRequest,
    OptimizeFromFeedbackResponse,
    ReviewQueueItemResponse,
)

router = APIRouter(prefix="/hitl", tags=["hitl"])


@router.get("/review-queue", response_model=list[ReviewQueueItemResponse])
def review_queue(
    response: Response,
    min_score: float = Query(default=0.75, ge=0.0, le=1.0),
    limit: int = Query(default=50, ge=1, le=500),
    service: HITLService = Depends(get_hitl_service),
) -> list[ReviewQueueItemResponse]:
    set_deprecation_headers(response, replacement="/quality/runs/{quality_run_id}")
    items = service.get_review_queue(min_score=min_score, limit=limit)
    return [ReviewQueueItemResponse.model_validate(item) for item in items]


@router.post(
    "/optimize-from-feedback",
    response_model=OptimizeFromFeedbackResponse,
    status_code=status.HTTP_200_OK,
)
def optimize_from_feedback(
    payload: OptimizeFromFeedbackRequest,
    response: Response,
    service: HITLService = Depends(get_hitl_service),
) -> OptimizeFromFeedbackResponse:
    set_deprecation_headers(response, replacement="/quality/runs/{quality_run_id}/optimize")
    try:
        result = service.optimize_from_feedback(
            prompt_spec_id=payload.prompt_spec_id,
            eval_suite_id=payload.eval_suite_id,
            candidate_count=payload.candidate_count,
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
    return OptimizeFromFeedbackResponse.model_validate(result)
