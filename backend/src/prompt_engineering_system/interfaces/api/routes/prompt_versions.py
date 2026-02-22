from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from prompt_engineering_system.application.errors import EntityNotFoundError, ValidationError
from prompt_engineering_system.application.services.prompt_version_service import PromptVersionService
from prompt_engineering_system.interfaces.api.deps import get_prompt_version_service
from prompt_engineering_system.interfaces.api.schemas.prompt_version import (
    CreatePromptVersionRequest,
    PromptVersionResponse,
    RenderPromptRequest,
    RenderPromptResponse,
    UpdatePromptVersionStatusRequest,
    ValidateStructuredOutputRequest,
    ValidateStructuredOutputResponse,
)

router = APIRouter(prefix="/prompt-versions", tags=["prompt-versions"])


@router.post("", response_model=PromptVersionResponse, status_code=status.HTTP_201_CREATED)
def create_prompt_version(
    payload: CreatePromptVersionRequest,
    service: PromptVersionService = Depends(get_prompt_version_service),
) -> PromptVersionResponse:
    try:
        created = service.create_prompt_version(
            prompt_spec_id=payload.prompt_spec_id,
            semantic_version=payload.semantic_version,
            text_template=payload.text_template,
            variables=payload.variables,
            parent_version_id=payload.parent_version_id,
            mutation_metadata=payload.mutation_metadata,
            status=payload.status,
        )
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return PromptVersionResponse.model_validate(created)


@router.get("/{prompt_version_id}", response_model=PromptVersionResponse)
def get_prompt_version(
    prompt_version_id: UUID,
    service: PromptVersionService = Depends(get_prompt_version_service),
) -> PromptVersionResponse:
    item = service.get_prompt_version(prompt_version_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prompt version not found",
        )
    return PromptVersionResponse.model_validate(item)


@router.get("", response_model=list[PromptVersionResponse])
def list_prompt_versions(
    prompt_spec_id: UUID,
    service: PromptVersionService = Depends(get_prompt_version_service),
) -> list[PromptVersionResponse]:
    items = service.list_prompt_versions(prompt_spec_id)
    return [PromptVersionResponse.model_validate(item) for item in items]


@router.post("/{prompt_version_id}/render", response_model=RenderPromptResponse)
def render_prompt(
    prompt_version_id: UUID,
    payload: RenderPromptRequest,
    service: PromptVersionService = Depends(get_prompt_version_service),
) -> RenderPromptResponse:
    try:
        rendered = service.render_prompt(prompt_version_id=prompt_version_id, inputs=payload.inputs)
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return RenderPromptResponse(rendered_prompt=rendered)


@router.patch("/{prompt_version_id}/status", response_model=PromptVersionResponse)
def update_prompt_version_status(
    prompt_version_id: UUID,
    payload: UpdatePromptVersionStatusRequest,
    service: PromptVersionService = Depends(get_prompt_version_service),
) -> PromptVersionResponse:
    try:
        updated = service.update_prompt_version_status(
            prompt_version_id=prompt_version_id,
            status=payload.status,
        )
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return PromptVersionResponse.model_validate(updated)


@router.post(
    "/{prompt_version_id}/validate-output",
    response_model=ValidateStructuredOutputResponse,
)
def validate_structured_output(
    prompt_version_id: UUID,
    payload: ValidateStructuredOutputRequest,
    service: PromptVersionService = Depends(get_prompt_version_service),
) -> ValidateStructuredOutputResponse:
    try:
        service.validate_structured_output(
            prompt_version_id=prompt_version_id,
            output_payload=payload.output_payload,
        )
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ValidateStructuredOutputResponse(valid=True)
