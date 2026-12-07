import os
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.models.user import User

from app.repositories.postgres_application_repository import (
    PostgresApplicationRepository,
)

from app.repositories.postgres_interview_repository import (
    PostgresInterviewRepository,
)

from app.schemas.application import ApplicationCreate
from app.schemas.interview import InterviewCreate

IST = ZoneInfo("Asia/Kolkata")


@pytest.fixture(scope="session")
def pg_engine():
    url = os.getenv("TEST_DATABASE_URL")

    if not url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    parsed_url = make_url(url)

    if (
        parsed_url.get_backend_name() != "postgresql"
        or parsed_url.database != "careerflow_test"
    ):
        raise RuntimeError(
            "Integration tests require careerflow_test PostgreSQL database"
        )

    engine = create_engine(
        parsed_url,
        pool_pre_ping=True,
        connect_args={"options": "-c timezone=Asia/Kolkata"},
    )

    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def pg_session_factory(pg_engine):
    return sessionmaker(
        bind=pg_engine,
        autoflush=True,
        expire_on_commit=False,
    )


@pytest.fixture
def pg_db(pg_session_factory):
    # Dedicated disposable test database only.
    with pg_session_factory() as db:
        db.execute(
            text(
                "TRUNCATE TABLE application_status_history, "
                "interviews, applications, companies, users "
                "RESTART IDENTITY CASCADE"
            )
        )

        db.commit()

        try:
            yield db
        finally:
            db.rollback()


@pytest.fixture
def pg_user(pg_db):
    user = User(
        email="test@example.com",
        password_hash="test-only",
        full_name="Test User",
    )

    pg_db.add(user)
    pg_db.flush()

    return user


@pytest.fixture
def pg_app_repo(pg_db, pg_user):
    return PostgresApplicationRepository(
        db=pg_db,
        user_id=pg_user.id,
    )


@pytest.fixture
def pg_int_repo(pg_db, pg_user):
    return PostgresInterviewRepository(
        db=pg_db,
        user_id=pg_user.id,
    )


@pytest.fixture
def pg_application_payload():
    return ApplicationCreate(
        company_name="Microsoft",
        job_title="Backend Engineer",
        job_url="https://example.com/jobs/123",
        applied_date=date.today(),
        salary_expected=1000000,
        notes="Test application",
    )


@pytest.fixture
def pg_application(pg_app_repo, pg_application_payload):
    return pg_app_repo.create(pg_application_payload)


@pytest.fixture
def pg_interview_payload(pg_application):
    return InterviewCreate(
        application_id=pg_application["id"],
        round_number=1,
        interview_type="TECHNICAL",
        scheduled_at=datetime.now(IST) + timedelta(days=1),
        duration_minutes=60,
        meeting_url="https://example.com/interview",
    )


@pytest.fixture
def pg_interview(pg_int_repo, pg_interview_payload):
    return pg_int_repo.create(pg_interview_payload)
