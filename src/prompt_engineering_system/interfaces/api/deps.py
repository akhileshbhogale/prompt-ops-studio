from fastapi import Depends
from sqlalchemy.orm import Session

from prompt_engineering_system.application.use_case_service import UseCaseService
from prompt_engineering_system.domain.repositories import UseCaseRepository
from prompt_engineering_system.infrastructure.db.session import get_db_session
from prompt_engineering_system.infrastructure.repositories.sqlalchemy_use_case_repository import (
    SQLAlchemyUseCaseRepository,
)


def get_use_case_repository(db: Session = Depends(get_db_session)) -> UseCaseRepository:
    return SQLAlchemyUseCaseRepository(db)


def get_use_case_service(
    repository: UseCaseRepository = Depends(get_use_case_repository),
) -> UseCaseService:
    return UseCaseService(repository=repository)


__all__ = [
    "get_use_case_repository",
    "get_use_case_service",
]
