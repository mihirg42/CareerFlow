from app.schemas.application import ApplicationListQuery
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import inspect, select, func

from app.main import app

from app.models import (
    Application,
    ApplicationStatusHistory,
    User,
)

from app.repositories.postgres_application_repository import (
    PostgresApplicationRepository,
)

from app.schemas.application import ApplicationStatus

IST = ZoneInfo("Asia/Kolkata")


EXPECTED_INDEXES = [
    (
        "applications",
        "ix_applications_user_id_id",
        ["user_id", "id"],
    ),
    (
        "applications",
        "ix_applications_user_id_status",
        ["user_id", "status"],
    ),
    (
        "applications",
        "ix_applications_company_id",
        ["company_id"],
    ),
    (
        "application_status_history",
        "ix_application_status_history_application_id",
        ["application_id"],
    ),
]


# ==========================================
# Helper functions
# ==========================================


def get_indexes(engine, table_name):
    return {
        index["name"]: index
        for index in inspect(engine).get_indexes(
            table_name,
            schema="public",
        )
    }


# ==========================================
# Fixtures
# ==========================================


@pytest.fixture
def index_client(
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


@pytest.fixture
def schedule_payload():
    return {
        "round_number": 1,
        "interview_type": "TECHNICAL",
        "scheduled_at": (datetime.now(IST) + timedelta(days=1)).isoformat(),
        "duration_minutes": 60,
    }


# ==========================================
# Tests 1-4: Index existence
# ==========================================


@pytest.mark.parametrize(
    "table_name,index_name,columns",
    EXPECTED_INDEXES,
)
def test_index_exists(
    pg_engine,
    table_name,
    index_name,
    columns,
):
    indexes = get_indexes(pg_engine, table_name)

    assert index_name in indexes


# ==========================================
# Tests 5-8: Index definition
# ==========================================


@pytest.mark.parametrize(
    "table_name,index_name,columns",
    EXPECTED_INDEXES,
)
def test_index_definition(
    pg_engine,
    table_name,
    index_name,
    columns,
):
    indexes = get_indexes(pg_engine, table_name)

    index = indexes[index_name]

    # Column order must match the migration.
    assert index["column_names"] == columns

    # These are performance indexes,
    # not uniqueness constraints.
    assert index["unique"] is False

    # PostgreSQL uses B-tree by default.
    dialect_options = index.get("dialect_options", {})

    assert dialect_options.get("postgresql_using", "btree") == "btree"


# ==========================================
# Test 9: Existing interview uniqueness
# ==========================================


def test_interview_unique_constraint_preserved(pg_engine):
    constraints = inspect(pg_engine).get_unique_constraints(
        "interviews", schema="public"
    )

    constraint = next(
        (
            item
            for item in constraints
            if item["name"] == "uq_interviews_application_round"
        ),
        None,
    )

    assert constraint is not None

    assert constraint["column_names"] == [
        "application_id",
        "round_number",
    ]

    indexes = get_indexes(pg_engine, "interviews")

    index = indexes["uq_interviews_application_round"]

    assert index["unique"] is True

    assert index["column_names"] == [
        "application_id",
        "round_number",
    ]


# ==========================================
# Test 10: Existing database constraints
# ==========================================


def test_application_constraints_preserved(pg_engine):
    inspector = inspect(pg_engine)

    primary_key = inspector.get_pk_constraint(
        "applications",
        schema="public",
    )

    assert primary_key["constrained_columns"] == ["id"]

    foreign_keys = {
        item["name"]: item
        for item in inspector.get_foreign_keys(
            "applications",
            schema="public",
        )
    }

    user_fk = foreign_keys["fk_applications_user"]

    assert user_fk["constrained_columns"] == ["user_id"]
    assert user_fk["referred_table"] == "users"
    assert user_fk["referred_columns"] == ["id"]

    company_fk = foreign_keys["fk_applications_company"]

    assert company_fk["constrained_columns"] == ["company_id"]
    assert company_fk["referred_table"] == "companies"
    assert company_fk["referred_columns"] == ["id"]

    checks = {
        item["name"]
        for item in inspector.get_check_constraints(
            "applications",
            schema="public",
        )
    }

    assert "chk_applications_priority" in checks


# ==========================================
# Test 11: No redundant standalone index
# ==========================================


def test_no_redundant_user_id_index(pg_engine):
    indexes = get_indexes(pg_engine, "applications")

    standalone_user_indexes = [
        index["name"]
        for index in indexes.values()
        if index["column_names"] == ["user_id"]
    ]

    assert standalone_user_indexes == []


# ==========================================
# Test 12: Application repository correctness
# ==========================================


def test_application_listing_remains_ordered_and_scoped(
    pg_db,
    pg_app_repo,
    pg_application_payload,
):
    first = pg_app_repo.create(pg_application_payload)

    other_user = User(
        email="other-index-test@example.com",
        password_hash="test-only",
        full_name="Other User",
    )

    pg_db.add(other_user)
    pg_db.flush()

    other_repository = PostgresApplicationRepository(
        db=pg_db,
        user_id=other_user.id,
    )

    other = other_repository.create(pg_application_payload)

    second_payload = pg_application_payload.model_copy(
        update={"job_title": "Software Engineer"}
    )

    second = pg_app_repo.create(second_payload)

    applications, total = pg_app_repo.get_all(ApplicationListQuery())
    assert total == 2

    application_ids = [application["id"] for application in applications]

    assert application_ids == [
        first["id"],
        second["id"],
    ]

    assert other["id"] not in application_ids

    assert application_ids == sorted(application_ids)


# ==========================================
# Test 13: History correctness after indexing
# ==========================================


def test_status_history_remains_correct_after_indexing(
    pg_db,
    pg_app_repo,
    pg_application,
):
    application_id = pg_application["id"]

    pg_app_repo.update_status(
        application_id,
        ApplicationStatus.SHORTLISTED,
    )

    pg_app_repo.update_status(
        application_id,
        ApplicationStatus.INTERVIEW,
    )

    history = pg_db.scalars(
        select(ApplicationStatusHistory)
        .where(ApplicationStatusHistory.application_id == application_id)
        .order_by(ApplicationStatusHistory.id)
    ).all()

    assert len(history) == 3

    assert [(item.old_status, item.new_status) for item in history] == [
        (None, ApplicationStatus.APPLIED),
        (
            ApplicationStatus.APPLIED,
            ApplicationStatus.SHORTLISTED,
        ),
        (
            ApplicationStatus.SHORTLISTED,
            ApplicationStatus.INTERVIEW,
        ),
    ]

    application = pg_db.get(
        Application,
        application_id,
    )

    assert application.status == ApplicationStatus.INTERVIEW


# ==========================================
# Tests 14-16: Path parameter validation
# ==========================================


@pytest.mark.parametrize(
    "invalid_id,expected_error",
    [
        ("0", "greater_than"),
        ("-1", "greater_than"),
        ("abc", "int_parsing"),
    ],
)
def test_schedule_interview_rejects_invalid_path_id(
    index_client,
    pg_session_factory,
    schedule_payload,
    invalid_id,
    expected_error,
):
    response = index_client.post(
        f"/applications/{invalid_id}/schedule-interview",
        json=schedule_payload,
    )

    assert response.status_code == 422

    errors = response.json()["detail"]

    assert any(
        error["loc"] == ["path", "app_id"] and error["type"] == expected_error
        for error in errors
    )

    # Validation failure must not create records.
    from app.models import Interview

    with pg_session_factory() as db:
        interview_count = db.scalar(select(func.count()).select_from(Interview))

        assert interview_count == 0
