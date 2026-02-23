from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status

from prompt_engineering_system.application.errors import EntityNotFoundError
from prompt_engineering_system.application.services.eval_suite_service import EvalSuiteService
from prompt_engineering_system.interfaces.api.routes._deprecation import set_deprecation_headers
from prompt_engineering_system.interfaces.api.deps import get_eval_suite_service
from prompt_engineering_system.interfaces.api.schemas.eval_suite import (
    CreateEvalSuiteRequest,
    EvalSuiteResponse,
)

router = APIRouter(prefix="/eval-suites", tags=["eval-suites"])


@router.post("", response_model=EvalSuiteResponse, status_code=status.HTTP_201_CREATED)
def create_eval_suite(
    payload: CreateEvalSuiteRequest,
    response: Response,
    service: EvalSuiteService = Depends(get_eval_suite_service),
) -> EvalSuiteResponse:
    set_deprecation_headers(
        response,
        replacement="/quality/directives",
    )
    try:
        suite = service.create_eval_suite(
            use_case_id=payload.use_case_id,
            name=payload.name,
            dataset_ref=payload.dataset_ref,
            cases_json=payload.cases_json,
            metric_defs_json=payload.metric_defs_json,
            judge_config_json=payload.judge_config_json,
        )
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return EvalSuiteResponse.model_validate(suite)


@router.get("/{eval_suite_id}", response_model=EvalSuiteResponse)
def get_eval_suite(
    eval_suite_id: UUID,
    service: EvalSuiteService = Depends(get_eval_suite_service),
) -> EvalSuiteResponse:
    suite = service.get_eval_suite(eval_suite_id)
    if suite is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Eval suite not found")
    return EvalSuiteResponse.model_validate(suite)


@router.get("", response_model=list[EvalSuiteResponse])
def list_eval_suites(
    use_case_id: UUID,
    service: EvalSuiteService = Depends(get_eval_suite_service),
) -> list[EvalSuiteResponse]:
    suites = service.list_eval_suites(use_case_id)
    return [EvalSuiteResponse.model_validate(item) for item in suites]
