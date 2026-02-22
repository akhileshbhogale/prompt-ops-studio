from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from prompt_engineering_system.application.errors import (
    EntityNotFoundError,
    ExternalServiceError,
    ValidationError,
)
from prompt_engineering_system.application.services.prompt_run_service import PromptRunService
from prompt_engineering_system.interfaces.api.deps import get_prompt_run_service
from prompt_engineering_system.interfaces.api.schemas.prompt_run import (
    ExecutePromptRunRequest,
    PromptRunResponse,
)

router = APIRouter(prefix="/prompt-runs", tags=["prompt-runs"])


@router.post("/execute", response_model=PromptRunResponse, status_code=status.HTTP_201_CREATED)
def execute_prompt_run(
    payload: ExecutePromptRunRequest,
    service: PromptRunService = Depends(get_prompt_run_service),
) -> PromptRunResponse:
    try:
        run = service.execute_prompt_run(
            prompt_version_id=payload.prompt_version_id,
            inputs=payload.inputs,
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
    return PromptRunResponse.model_validate(run)


@router.get("/{model_run_id}", response_model=PromptRunResponse)
def get_prompt_run(
    model_run_id: UUID,
    service: PromptRunService = Depends(get_prompt_run_service),
) -> PromptRunResponse:
    run = service.get_model_run(model_run_id)
    if run is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model run not found")
    return PromptRunResponse.model_validate(run)


@router.get("", response_model=list[PromptRunResponse])
def list_prompt_runs(
    prompt_version_id: UUID,
    service: PromptRunService = Depends(get_prompt_run_service),
) -> list[PromptRunResponse]:
    try:
        runs = service.list_model_runs(prompt_version_id)
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return [PromptRunResponse.model_validate(run) for run in runs]

