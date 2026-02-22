from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from prompt_engineering_system.application.errors import EntityNotFoundError
from prompt_engineering_system.application.services.prompt_spec_service import PromptSpecService
from prompt_engineering_system.interfaces.api.deps import get_prompt_spec_service
from prompt_engineering_system.interfaces.api.schemas.prompt_spec import (
    CreatePromptSpecRequest,
    PromptSpecResponse,
)

router = APIRouter(prefix="/prompt-specs", tags=["prompt-specs"])


@router.post("", response_model=PromptSpecResponse, status_code=status.HTTP_201_CREATED)
def create_prompt_spec(
    payload: CreatePromptSpecRequest,
    service: PromptSpecService = Depends(get_prompt_spec_service),
) -> PromptSpecResponse:
    try:
        created = service.create_prompt_spec(
            use_case_id=payload.use_case_id,
            schema_id=payload.schema_id,
            output_schema_id=payload.output_schema_id,
            instruction_blocks=payload.instruction_blocks,
            tool_policy=payload.tool_policy,
            rag_policy=payload.rag_policy,
        )
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return PromptSpecResponse.model_validate(created)


@router.get("/{prompt_spec_id}", response_model=PromptSpecResponse)
def get_prompt_spec(
    prompt_spec_id: UUID,
    service: PromptSpecService = Depends(get_prompt_spec_service),
) -> PromptSpecResponse:
    item = service.get_prompt_spec(prompt_spec_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prompt spec not found")
    return PromptSpecResponse.model_validate(item)


@router.get("", response_model=list[PromptSpecResponse])
def list_prompt_specs(
    use_case_id: UUID,
    service: PromptSpecService = Depends(get_prompt_spec_service),
) -> list[PromptSpecResponse]:
    items = service.list_prompt_specs(use_case_id)
    return [PromptSpecResponse.model_validate(item) for item in items]

