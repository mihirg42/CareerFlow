from app.schemas.application import ApplicationListQuery
from fastapi.testclient import TestClient

from app.main import app
from app.dependencies import get_app_repository

from app.repositories.application_repository import (
    InMemoryApplicationRepository,
)
from app.repositories.interview_repository import InMemoryInterviewRepository

from app.services.application_service import (
    ApplicationService,
)

from app.schemas.application import ApplicationCreate


# Test 1: Verify constructor dependency injection
def test_service_uses_injected_repository(app_repository, int_repository):

    service = ApplicationService(
        repository=app_repository, interview_repository=int_repository
    )

    assert service.repository is app_repository


# Test 2: Verify shared repository state
def test_services_with_shared_repository(
    app_repository, application_data, int_repository
):

    service1 = ApplicationService(app_repository, int_repository)
    service2 = ApplicationService(app_repository, int_repository)

    created = service1.create(ApplicationCreate(**application_data))

    retrieved = service2.get_by_id(created["id"])

    assert service1 is not service2
    assert service1.repository is service2.repository
    assert retrieved == created


# Test 3: Verify isolated repository state
def test_services_with_separate_repositories(application_data):

    repo1 = InMemoryApplicationRepository()
    repo2 = InMemoryApplicationRepository()

    int_repo1 = InMemoryInterviewRepository()
    int_repo2 = InMemoryInterviewRepository()

    service1 = ApplicationService(repo1, int_repo1)
    service2 = ApplicationService(repo2, int_repo2)

    service1.create(ApplicationCreate(**application_data))

    assert service1.repository is not service2.repository
    assert service1.interview_repository is not service2.interview_repository

    assert len(service1.get_all(ApplicationListQuery())[0]) == 1
    assert service2.get_all(ApplicationListQuery()) == ([], 0)


# Test 4: Verify FastAPI dependency substitution
def test_repository_dependency_override(
    client,
    app_repository,
    application_data,
):
    assert get_app_repository in app.dependency_overrides

    assert app.dependency_overrides[get_app_repository]() is app_repository

    response = client.post(
        "/applications",
        json=application_data,
    )

    assert response.status_code == 201

    created = response.json()

    stored = app_repository.get_by_id(created["id"])

    assert stored["id"] == created["id"]

    assert stored["company_name"] == created["company_name"]

    assert stored["job_title"] == created["job_title"]
