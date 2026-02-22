from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from prompt_engineering_system.application.errors import ValidationError
from prompt_engineering_system.application.services.output_schema_service import OutputSchemaService
from prompt_engineering_system.interfaces.api.deps import get_output_schema_service
from prompt_engineering_system.interfaces.api.schemas.output_schema import (
    CreateOutputSchemaRequest,
    OutputSchemaResponse,
)

router = APIRouter(prefix="/output-schemas", tags=["output-schemas"])


@router.post("", response_model=OutputSchemaResponse, status_code=status.HTTP_201_CREATED)
def create_output_schema(
    payload: CreateOutputSchemaRequest,
    service: OutputSchemaService = Depends(get_output_schema_service),
) -> OutputSchemaResponse:
    try:
        created = service.create_output_schema(
            name=payload.name,
            version=payload.version,
            schema_json=payload.schema_json,
        )
    except ValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return OutputSchemaResponse.model_validate(created)


@router.get("", response_model=list[OutputSchemaResponse])
def list_output_schemas(
    service: OutputSchemaService = Depends(get_output_schema_service),
) -> list[OutputSchemaResponse]:
    items = service.list_output_schemas()
    return [OutputSchemaResponse.model_validate(item) for item in items]


@router.get("/{output_schema_id}", response_model=OutputSchemaResponse)
def get_output_schema(
    output_schema_id: UUID,
    service: OutputSchemaService = Depends(get_output_schema_service),
) -> OutputSchemaResponse:
    item = service.get_output_schema(output_schema_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Output schema not found")
    return OutputSchemaResponse.model_validate(item)

