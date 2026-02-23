from fastapi import APIRouter, Depends, HTTPException, Response, status

from prompt_engineering_system.application.errors import (
    EntityNotFoundError,
    ExternalServiceError,
    ValidationError,
)
from prompt_engineering_system.application.services.prompt_workflow_service import PromptWorkflowService
from prompt_engineering_system.interfaces.api.deps import get_prompt_workflow_service
from prompt_engineering_system.interfaces.api.routes._deprecation import set_deprecation_headers
from prompt_engineering_system.interfaces.api.schemas.workflow import (
    GeneratePromptWorkflowRequest,
    GeneratePromptWorkflowResponse,
    OptimizePromptWorkflowRequest,
    OptimizePromptWorkflowResponse,
)

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.post(
    "/generate-prompt",
    response_model=GeneratePromptWorkflowResponse,
    status_code=status.HTTP_201_CREATED,
)
def generate_prompt(
    payload: GeneratePromptWorkflowRequest,
    service: PromptWorkflowService = Depends(get_prompt_workflow_service),
) -> GeneratePromptWorkflowResponse:
    try:
        result = service.generate_prompt(
            use_case_id=payload.use_case_id,
            schema_id=payload.schema_id,
            output_schema_id=payload.output_schema_id,
        )
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except ExternalServiceError as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    return GeneratePromptWorkflowResponse.model_validate(result)


@router.post(
    "/optimize-prompt",
    response_model=OptimizePromptWorkflowResponse,
    status_code=status.HTTP_200_OK,
)
def optimize_prompt(
    payload: OptimizePromptWorkflowRequest,
    response: Response,
    service: PromptWorkflowService = Depends(get_prompt_workflow_service),
) -> OptimizePromptWorkflowResponse:
    set_deprecation_headers(response, replacement="/quality/runs/{quality_run_id}/optimize")
    try:
        result = service.optimize_prompt(
            prompt_spec_id=payload.prompt_spec_id,
            eval_suite_id=payload.eval_suite_id,
            base_prompt_version_id=payload.base_prompt_version_id,
            candidate_count=payload.candidate_count,
            min_overall_score=payload.min_overall_score,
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
    return OptimizePromptWorkflowResponse.model_validate(result)
