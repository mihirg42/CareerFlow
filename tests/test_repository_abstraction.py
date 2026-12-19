from app.schemas.application import ApplicationListQuery
from app.repositories.base import BaseApplicationRepository
from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationStatus,
)
from app.repositories.application_repository import (
    InMemoryApplicationRepository,
)
from app.services.application_service import ApplicationService
from app.dependencies import get_app_repository, get_int_repository
from app.repositories.interview_repository import (
    InMemoryInterviewRepository,
)
from app.main import app
from app.exceptions import ApplicationNotFoundError
from fastapi.testclient import TestClient
from datetime import datetime
from zoneinfo import ZoneInfo
import pytest


class FakeApplicationRepository(BaseApplicationRepository):

    def __init__(self):
        self.application = None

    def get_all(self, query: ApplicationListQuery) -> tuple[list[dict], int]:
        if self.application is None:
            return [], 0

        return [self.application.copy()], 1

    def get_by_id(self, app_id: int) -> dict:
        if self.application is None or self.application["id"] != app_id:
            raise ApplicationNotFoundError(f"Application with ID {app_id} not found")

        return self.application.copy()

    def create(self, app1: ApplicationCreate) -> dict:
        now = datetime.now(ZoneInfo("Asia/Kolkata"))

        self.application = {
            **app1.model_dump(),
            "id": 100,
            "status": ApplicationStatus.APPLIED,
            "created_at": now,
            "updated_at": now,
        }

        return self.application.copy()

    def update(self, app_id: int, app1: ApplicationUpdate) -> dict:

        application = self.get_by_id(app_id)
        application.update(app1.model_dump())
        application["updated_at"] = datetime.now(ZoneInfo("Asia/Kolkata"))

        self.application = application

        return application.copy()

    def update_status(self, app_id: int, status: ApplicationStatus) -> dict:

        application = self.get_by_id(app_id)
        application["status"] = status
        application["updated_at"] = datetime.now(ZoneInfo("Asia/Kolkata"))

        self.application = application

        return application.copy()

    def delete(self, app_id: int) -> None:
        self.get_by_id(app_id)
        self.application = None


def test_abstract_repository_instantiation():
    with pytest.raises(TypeError):
        BaseApplicationRepository()


def test_incomplete_repository_instantiation():
    class TestRepository(BaseApplicationRepository):

        def get_all(self, query: ApplicationListQuery) -> tuple[list[dict], int]: ...

        def get_by_id(self, app_id: int) -> dict: ...

        def create(self, app1: ApplicationCreate) -> dict: ...

        def update(self, app_id: int, app1: ApplicationUpdate) -> dict: ...

        # def delete(self, app_id: int) -> None: ...

        def update_status(self, app_id: int, status: ApplicationStatus) -> dict: ...

    with pytest.raises(TypeError):
        TestRepository()


def test_concrete_repository_implementation():
    repository = InMemoryApplicationRepository()

    assert isinstance(repository, BaseApplicationRepository)

    assert issubclass(InMemoryApplicationRepository, BaseApplicationRepository)

    assert repository.get_all(ApplicationListQuery()) == ([], 0)


def test_service_with_fake_repository(application_data):
    repository = FakeApplicationRepository()
    interview_repository = InMemoryInterviewRepository()
    service = ApplicationService(repository, interview_repository)

    created = service.create(ApplicationCreate(**application_data))

    assert service.repository is repository
    assert created["id"] == 100
    assert created["status"] == ApplicationStatus.APPLIED

    retrieved = service.get_by_id(100)

    assert retrieved == created

    updated = service.update_status(100, ApplicationStatus.SHORTLISTED)

    assert updated["status"] == ApplicationStatus.SHORTLISTED

    service.delete(100)

    assert service.get_all(ApplicationListQuery()) == ([], 0)


def test_fake_repository_dependency_override(application_data):
    fake_repository = FakeApplicationRepository()
    interview_repository = InMemoryInterviewRepository()

    app.dependency_overrides[get_app_repository] = lambda: fake_repository

    app.dependency_overrides[get_int_repository] = lambda: interview_repository

    try:
        with TestClient(app) as client:

            response = client.post("/applications", json=application_data)

            assert response.status_code == 201

            created = response.json()

            assert created["id"] == 100
            assert created["status"] == "APPLIED"

            response = client.get("/applications/100")

            assert response.status_code == 200
            assert response.json() == created

            assert (
                fake_repository.get_by_id(100)["company_name"]
                == application_data["company_name"]
            )

    finally:
        app.dependency_overrides.pop(get_app_repository, None)
        app.dependency_overrides.pop(get_int_repository, None)
