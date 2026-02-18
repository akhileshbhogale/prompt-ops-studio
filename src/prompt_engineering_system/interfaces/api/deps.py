from fastapi import Depends
from sqlalchemy.orm import Session

from prompt_engineering_system.application.output_schema_service import OutputSchemaService
from prompt_engineering_system.application.prompt_spec_service import PromptSpecService
from prompt_engineering_system.application.prompt_version_service import PromptVersionService
from prompt_engineering_system.application.use_case_service import UseCaseService
from prompt_engineering_system.domain.repositories import (
    OutputSchemaRepository,
    PromptSpecRepository,
    PromptVersionRepository,
    UseCaseRepository,
)
from prompt_engineering_system.infrastructure.db.session import get_db_session
from prompt_engineering_system.infrastructure.repositories import (
    SQLAlchemyOutputSchemaRepository,
    SQLAlchemyPromptSpecRepository,
    SQLAlchemyPromptVersionRepository,
    SQLAlchemyUseCaseRepository,
)


def get_use_case_repository(db: Session = Depends(get_db_session)) -> UseCaseRepository:
    return SQLAlchemyUseCaseRepository(db)


def get_use_case_service(
    repository: UseCaseRepository = Depends(get_use_case_repository),
) -> UseCaseService:
    return UseCaseService(repository=repository)


def get_output_schema_repository(
    db: Session = Depends(get_db_session),
) -> OutputSchemaRepository:
    return SQLAlchemyOutputSchemaRepository(db)


def get_prompt_spec_repository(
    db: Session = Depends(get_db_session),
) -> PromptSpecRepository:
    return SQLAlchemyPromptSpecRepository(db)


def get_prompt_version_repository(
    db: Session = Depends(get_db_session),
) -> PromptVersionRepository:
    return SQLAlchemyPromptVersionRepository(db)


def get_output_schema_service(
    repository: OutputSchemaRepository = Depends(get_output_schema_repository),
) -> OutputSchemaService:
    return OutputSchemaService(repository=repository)


def get_prompt_spec_service(
    prompt_spec_repository: PromptSpecRepository = Depends(get_prompt_spec_repository),
    use_case_repository: UseCaseRepository = Depends(get_use_case_repository),
    output_schema_repository: OutputSchemaRepository = Depends(get_output_schema_repository),
) -> PromptSpecService:
    return PromptSpecService(
        prompt_spec_repository=prompt_spec_repository,
        use_case_repository=use_case_repository,
        output_schema_repository=output_schema_repository,
    )


def get_prompt_version_service(
    prompt_version_repository: PromptVersionRepository = Depends(get_prompt_version_repository),
    prompt_spec_repository: PromptSpecRepository = Depends(get_prompt_spec_repository),
    output_schema_repository: OutputSchemaRepository = Depends(get_output_schema_repository),
) -> PromptVersionService:
    return PromptVersionService(
        prompt_version_repository=prompt_version_repository,
        prompt_spec_repository=prompt_spec_repository,
        output_schema_repository=output_schema_repository,
    )


__all__ = [
    "get_output_schema_repository",
    "get_output_schema_service",
    "get_prompt_spec_repository",
    "get_prompt_spec_service",
    "get_prompt_version_repository",
    "get_prompt_version_service",
    "get_use_case_repository",
    "get_use_case_service",
]
