from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.config import get_dev_user_id
from app.models.user import User

from app.repositories.base import (
    BaseApplicationRepository,
    BaseInterviewRepository,
)

from app.repositories.postgres_application_repository import (
    PostgresApplicationRepository,
)

from app.repositories.postgres_interview_repository import (
    PostgresInterviewRepository,
)

from app.services.application_service import ApplicationService
from app.services.interview_service import InterviewService


def get_session():
    # Lazy import keeps database configuration optional
    # for tests that override both repositories.
    from app.db.session import get_db

    yield from get_db()


SessionDep = Annotated[
    Session,
    Depends(get_session, scope="function"),
]


def get_current_user_id(db: SessionDep) -> int:
    user_id = get_dev_user_id()

    if db.get(User, user_id) is None:
        raise RuntimeError("Configured development user does not exist")

    return user_id


UserIdDep = Annotated[
    int,
    Depends(get_current_user_id),
]


def get_app_repository(
    db: SessionDep,
    user_id: UserIdDep,
) -> BaseApplicationRepository:
    return PostgresApplicationRepository(
        db=db,
        user_id=user_id,
    )


def get_int_repository(
    db: SessionDep,
    user_id: UserIdDep,
) -> BaseInterviewRepository:
    return PostgresInterviewRepository(
        db=db,
        user_id=user_id,
    )


def get_app_service(
    repo: Annotated[
        BaseApplicationRepository,
        Depends(get_app_repository),
    ],
    interview_repo: Annotated[
        BaseInterviewRepository,
        Depends(get_int_repository),
    ],
) -> ApplicationService:
    return ApplicationService(
        repository=repo,
        interview_repository=interview_repo,
    )


def get_int_service(
    repo: Annotated[
        BaseInterviewRepository,
        Depends(get_int_repository),
    ],
    application_repo: Annotated[
        BaseApplicationRepository,
        Depends(get_app_repository),
    ],
) -> InterviewService:
    return InterviewService(
        repository=repo,
        application_repository=application_repo,
    )
