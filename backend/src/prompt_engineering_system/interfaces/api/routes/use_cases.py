from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from prompt_engineering_system.application.errors import EntityNotFoundError
from prompt_engineering_system.application.services.use_case_service import UseCaseService
from prompt_engineering_system.application.services.workspace_service import WorkspaceService
from prompt_engineering_system.interfaces.api.deps import (
    get_use_case_service,
    get_workspace_service,
)
from prompt_engineering_system.interfaces.api.schemas.use_case import (
    CreateUseCaseRequest,
    UseCaseResponse,
    WorkspaceSnapshotResponse,
)

router = APIRouter(prefix="/use-cases", tags=["use-cases"])


@router.post("", response_model=UseCaseResponse, status_code=status.HTTP_201_CREATED)
def create_use_case(
    payload: CreateUseCaseRequest,
    service: UseCaseService = Depends(get_use_case_service),
) -> UseCaseResponse:
    created = service.create_use_case(
        name=payload.name,
        domain=payload.domain,
        objective=payload.objective,
        constraints_json=payload.constraints_json,
        risk_tier=payload.risk_tier,
        owner_team=payload.owner_team,
    )
    return UseCaseResponse.model_validate(created)


@router.get("", response_model=list[UseCaseResponse])
def list_use_cases(
    service: UseCaseService = Depends(get_use_case_service),
) -> list[UseCaseResponse]:
    items = service.list_use_cases()
    return [UseCaseResponse.model_validate(item) for item in items]


@router.get("/{use_case_id}", response_model=UseCaseResponse)
def get_use_case(
    use_case_id: UUID,
    service: UseCaseService = Depends(get_use_case_service),
) -> UseCaseResponse:
    item = service.get_use_case(use_case_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Use case not found")
    return UseCaseResponse.model_validate(item)


@router.get("/{use_case_id}/workspace", response_model=WorkspaceSnapshotResponse)
def get_workspace(
    use_case_id: UUID,
    service: WorkspaceService = Depends(get_workspace_service),
) -> WorkspaceSnapshotResponse:
    try:
        workspace = service.get_workspace(use_case_id)
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return WorkspaceSnapshotResponse.model_validate(workspace)
