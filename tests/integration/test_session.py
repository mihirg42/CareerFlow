import pytest

from unittest.mock import MagicMock
from sqlalchemy import select

from app.models.user import User
from app.models.application import Application
from app.models.company import Company

from app.repositories.postgres_application_repository import (
    PostgresApplicationRepository,
)


@pytest.fixture
def session_module(monkeypatch):
    monkeypatch.setenv("DB_USER", "test")
    monkeypatch.setenv("DB_PASSWORD", "test")
    monkeypatch.setenv("DB_NAME", "careerflow_test")

    from app.db import session

    return session


def test_session_commits_on_success(
    monkeypatch,
    session_module,
):
    mock_db = MagicMock()

    monkeypatch.setattr(
        session_module,
        "SessionLocal",
        lambda: mock_db,
    )

    dependency = session_module.get_db()

    assert next(dependency) is mock_db

    with pytest.raises(StopIteration):
        next(dependency)

    mock_db.commit.assert_called_once()
    mock_db.rollback.assert_not_called()
    mock_db.close.assert_called_once()


def test_session_rolls_back_on_failure(
    monkeypatch,
    session_module,
):
    mock_db = MagicMock()

    monkeypatch.setattr(
        session_module,
        "SessionLocal",
        lambda: mock_db,
    )

    dependency = session_module.get_db()

    next(dependency)

    with pytest.raises(ValueError):
        dependency.throw(ValueError("Operation failed"))

    mock_db.commit.assert_not_called()
    mock_db.rollback.assert_called_once()
    mock_db.close.assert_called_once()


def test_session_handles_commit_failure(
    monkeypatch,
    session_module,
):
    mock_db = MagicMock()

    mock_db.commit.side_effect = RuntimeError("Commit failed")

    monkeypatch.setattr(
        session_module,
        "SessionLocal",
        lambda: mock_db,
    )

    dependency = session_module.get_db()

    next(dependency)

    with pytest.raises(RuntimeError, match="Commit failed"):
        next(dependency)

    mock_db.rollback.assert_called_once()
    mock_db.close.assert_called_once()


def test_persistence_across_sessions(
    pg_db,
    pg_session_factory,
    pg_app_repo,
    pg_application_payload,
    pg_user,
):
    user_id = pg_user.id

    application = pg_app_repo.create(pg_application_payload)

    pg_db.commit()

    with pg_session_factory() as new_db:
        repo = PostgresApplicationRepository(
            db=new_db,
            user_id=user_id,
        )

        assert repo.get_by_id(application["id"]) == application


def test_rollback_application_and_company(
    pg_db,
    pg_session_factory,
    pg_app_repo,
    pg_application_payload,
):
    # Preserve the test user but not the application.
    pg_db.commit()

    pg_app_repo.create(pg_application_payload)

    pg_db.rollback()

    with pg_session_factory() as new_db:
        assert new_db.scalars(select(Application)).all() == []

        assert new_db.scalars(select(Company)).all() == []


def test_shared_repository_session(
    pg_db,
    pg_app_repo,
    pg_int_repo,
):
    assert pg_app_repo.db is pg_int_repo.db
    assert pg_app_repo.db is pg_db
