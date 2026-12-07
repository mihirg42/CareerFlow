import pytest

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.models.application import Application
from app.models.user import User
from app.models.interview import Interview


@pytest.fixture
def pg_client(
    monkeypatch,
    pg_db,
    pg_user,
    pg_session_factory,
):
    user_id = pg_user.id

    pg_db.commit()

    monkeypatch.setenv("DB_USER", "test")
    monkeypatch.setenv("DB_PASSWORD", "test")
    monkeypatch.setenv("DB_NAME", "careerflow_test")
    monkeypatch.setenv("DEV_USER_ID", str(user_id))

    from app.db import session

    monkeypatch.setattr(
        session,
        "SessionLocal",
        pg_session_factory,
    )

    with TestClient(app) as client:
        yield client


def test_api_create_persists(
    pg_client,
    pg_session_factory,
    pg_application_payload,
):
    response = pg_client.post(
        "/applications",
        json=pg_application_payload.model_dump(mode="json"),
    )

    assert response.status_code == 201

    app_id = response.json()["id"]

    with pg_session_factory() as db:
        assert db.get(Application, app_id) is not None


def test_api_get_application(
    pg_client,
    pg_application_payload,
):
    response = pg_client.post(
        "/applications",
        json=pg_application_payload.model_dump(mode="json"),
    )

    assert response.status_code == 201

    app_id = response.json()["id"]

    response = pg_client.get(f"/applications/{app_id}")

    assert response.status_code == 200
    assert response.json()["company_name"] == "Microsoft"


def test_api_create_interview(
    pg_client,
    pg_application_payload,
):
    response = pg_client.post(
        "/applications",
        json=pg_application_payload.model_dump(mode="json"),
    )

    assert response.status_code == 201

    app_id = response.json()["id"]

    response = pg_client.patch(
        f"/applications/{app_id}/status",
        json={"status": "SHORTLISTED"},
    )

    assert response.status_code == 200

    data = {
        "application_id": app_id,
        "round_number": 1,
        "interview_type": "TECHNICAL",
        "scheduled_at": (
            datetime.now(ZoneInfo("Asia/Kolkata")) + timedelta(days=1)
        ).isoformat(),
        "duration_minutes": 60,
    }

    data["application_id"] = app_id

    response = pg_client.post(
        "/interviews",
        json=data,
    )

    assert response.status_code == 201
    assert response.json()["application_id"] == app_id


def test_repository_persists_across_requests(
    pg_client,
    application_data,
):
    assert app.dependency_overrides == {}

    response = pg_client.post(
        "/applications",
        json=application_data,
    )

    assert response.status_code == 201

    created = response.json()
    app_id = created["id"]

    response = pg_client.get(f"/applications/{app_id}")

    assert response.status_code == 200
    assert response.json() == created
