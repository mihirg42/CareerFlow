import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.services.application_service import ApplicationService
from app.repositories.base import BaseApplicationRepository, BaseInterviewRepository
from app.repositories.application_repository import InMemoryApplicationRepository
from app.repositories.interview_repository import InMemoryInterviewRepository

from app.dependencies import (
    get_app_repository,
    get_app_service,
    get_int_repository,
    get_int_service,
)
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from app.schemas.application import ApplicationCreate, ApplicationStatus

# conftest.py is a special local plugin file in pytest used to share fixtures, hooks, and configuration across multiple test files without needing explicit imports.
# When you run pytest, it automatically discovers any conftest.py file in your test directory and makes its contents available to all tests in that directory and its subdirectories.


@pytest.fixture
def app_repository() -> BaseApplicationRepository:
    return InMemoryApplicationRepository()


@pytest.fixture
def int_repository() -> BaseInterviewRepository:
    return InMemoryInterviewRepository()


@pytest.fixture
def app_service(
    app_repository: BaseApplicationRepository, int_repository: BaseInterviewRepository
) -> ApplicationService:
    return get_app_service(app_repository, int_repository)


@pytest.fixture
def client(
    app_repository: BaseApplicationRepository,
    int_repository: BaseInterviewRepository,
):
    app.dependency_overrides[get_app_repository] = lambda: app_repository

    app.dependency_overrides[get_int_repository] = lambda: int_repository

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_app_repository, None)
        app.dependency_overrides.pop(get_int_repository, None)


@pytest.fixture
def application_data():
    return {
        "company_name": "Microsoft",
        "job_title": "Software Engineer",
        "job_url": "https://example.com/jobs/123",
        "applied_date": "2026-11-26",
        "salary_expected": 1500000,
        "notes": "Applied through company website",
    }


@pytest.fixture
def created_application(client, application_data):
    response = client.post("/applications", json=application_data)

    assert response.status_code == 201

    return response.json()


@pytest.fixture
def interview_service(app_repository, int_repository):
    return get_int_service(int_repository, app_repository)


@pytest.fixture
def eligible_application(app_service, application_data):
    application = app_service.create(ApplicationCreate(**application_data))

    return app_service.update_status(
        application["id"],
        ApplicationStatus.SHORTLISTED,
    )


@pytest.fixture
def interview_data():
    ist = ZoneInfo("Asia/Kolkata")

    return {
        "application_id": 1,
        "round_number": 1,
        "interview_type": "TECHNICAL",
        "scheduled_at": (datetime.now(ist) + timedelta(days=1)).isoformat(),
        "duration_minutes": 60,
        "meeting_url": "https://example.com/interview",
        "interviewer_name": "John Doe",
        "feedback": None,
    }
