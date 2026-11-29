from app.repositories.base import BaseApplicationRepository
from app.repositories.application_repository import InMemoryApplicationRepository
from app.services.application_service import ApplicationService
from typing import Annotated
from fastapi import Depends

repository = InMemoryApplicationRepository()


def get_repository() -> BaseApplicationRepository:
    return repository


def get_service(
    repo: Annotated[BaseApplicationRepository, Depends(get_repository)],
) -> ApplicationService:
    return ApplicationService(repository=repo)
