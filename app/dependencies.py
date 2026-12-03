from app.repositories.base import BaseApplicationRepository, BaseInterviewRepository
from app.repositories.application_repository import InMemoryApplicationRepository
from app.repositories.interview_repository import InMemoryInterviewRepository
from app.services.application_service import ApplicationService
from app.services.interview_service import InterviewService
from typing import Annotated
from fastapi import Depends

app_repository = InMemoryApplicationRepository()


def get_app_repository() -> BaseApplicationRepository:
    return app_repository


int_repository = InMemoryInterviewRepository()


def get_int_repository() -> BaseInterviewRepository:
    return int_repository


def get_app_service(
    repo: Annotated[BaseApplicationRepository, Depends(get_app_repository)],
    interview_repo: Annotated[BaseInterviewRepository, Depends(get_int_repository)],
) -> ApplicationService:
    return ApplicationService(repository=repo, interview_repository=interview_repo)


def get_int_service(
    repo: Annotated[BaseInterviewRepository, Depends(get_int_repository)],
    application_repo: Annotated[BaseApplicationRepository, Depends(get_app_repository)],
) -> InterviewService:
    return InterviewService(repository=repo, application_repository=application_repo)
