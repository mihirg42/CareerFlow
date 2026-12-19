from app.schemas.application import ApplicationListQuery
import pytest

from sqlalchemy import select, func

from app.models.application import Application
from app.models.company import Company
from app.models.user import User
from app.models.application_status_history import (
    ApplicationStatusHistory,
)

from app.repositories.postgres_application_repository import (
    PostgresApplicationRepository,
)

from app.schemas.application import (
    ApplicationUpdate,
    ApplicationStatus,
)

from app.exceptions import ApplicationNotFoundError

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier


def test_create_application(pg_application):
    assert pg_application["id"] > 0

    assert pg_application["status"] == ApplicationStatus.APPLIED

    assert pg_application["company_name"] == "Microsoft"

    assert pg_application["created_at"].tzinfo is not None

    assert pg_application["updated_at"].tzinfo is not None


def test_get_all(
    pg_app_repo,
    pg_application,
    pg_application_payload,
):
    second = pg_app_repo.create(pg_application_payload)

    applications, total = pg_app_repo.get_all(ApplicationListQuery())
    assert total == 2

    assert [app["id"] for app in applications] == [
        pg_application["id"],
        second["id"],
    ]


def test_get_by_id(pg_app_repo, pg_application):
    result = pg_app_repo.get_by_id(pg_application["id"])

    assert result == pg_application


def test_get_missing_application(pg_app_repo):
    with pytest.raises(ApplicationNotFoundError):
        pg_app_repo.get_by_id(999999)


def test_company_reused(
    pg_db,
    pg_app_repo,
    pg_application_payload,
):
    first = pg_app_repo.create(pg_application_payload)
    second = pg_app_repo.create(pg_application_payload)

    first_model = pg_db.get(
        Application,
        first["id"],
    )

    second_model = pg_db.get(
        Application,
        second["id"],
    )

    assert first_model.company_id == second_model.company_id

    count = pg_db.scalar(select(func.count()).select_from(Company))

    assert count == 1


def test_update_application(
    pg_app_repo,
    pg_application,
    pg_application_payload,
):
    data = pg_application_payload.model_dump()

    data["company_name"] = "Google"
    data["job_title"] = "Software Engineer"

    result = pg_app_repo.update(
        pg_application["id"],
        ApplicationUpdate(
            **data,
            status=ApplicationStatus.SHORTLISTED,
        ),
    )

    assert result["company_name"] == "Google"
    assert result["job_title"] == "Software Engineer"
    assert result["status"] == ApplicationStatus.SHORTLISTED


def test_update_status(pg_app_repo, pg_application):
    result = pg_app_repo.update_status(
        pg_application["id"],
        ApplicationStatus.SHORTLISTED,
    )

    assert result["status"] == ApplicationStatus.SHORTLISTED


def test_status_history(
    pg_db,
    pg_app_repo,
    pg_application,
):
    pg_app_repo.update_status(
        pg_application["id"],
        ApplicationStatus.SHORTLISTED,
    )

    history = pg_db.scalars(
        select(ApplicationStatusHistory)
        .where(ApplicationStatusHistory.application_id == pg_application["id"])
        .order_by(ApplicationStatusHistory.id)
    ).all()

    assert len(history) == 2

    assert history[0].old_status is None

    assert history[0].new_status == ApplicationStatus.APPLIED

    assert history[1].old_status == ApplicationStatus.APPLIED

    assert history[1].new_status == ApplicationStatus.SHORTLISTED


def test_no_duplicate_status_history(
    pg_db,
    pg_app_repo,
    pg_application,
):
    pg_app_repo.update_status(
        pg_application["id"],
        ApplicationStatus.APPLIED,
    )

    count = pg_db.scalar(
        select(func.count())
        .select_from(ApplicationStatusHistory)
        .where(ApplicationStatusHistory.application_id == pg_application["id"])
    )

    assert count == 1


def test_delete_application(
    pg_app_repo,
    pg_application,
):
    pg_app_repo.delete(pg_application["id"])

    with pytest.raises(ApplicationNotFoundError):
        pg_app_repo.get_by_id(pg_application["id"])


def test_application_user_isolation(
    pg_db,
    pg_application,
):
    other_user = User(
        email="other@example.com",
        password_hash="test-only",
        full_name="Other User",
    )

    pg_db.add(other_user)
    pg_db.flush()

    other_repo = PostgresApplicationRepository(
        db=pg_db,
        user_id=other_user.id,
    )

    assert other_repo.get_all(ApplicationListQuery()) == ([], 0)

    with pytest.raises(ApplicationNotFoundError):
        other_repo.get_by_id(pg_application["id"])

    with pytest.raises(ApplicationNotFoundError):
        other_repo.delete(pg_application["id"])


def test_concurrent_company_creation(
    pg_db,
    pg_user,
    pg_session_factory,
    pg_application_payload,
):
    user_id = pg_user.id

    pg_db.commit()

    barrier = Barrier(2)

    def create_application():
        with pg_session_factory() as db:
            repo = PostgresApplicationRepository(
                db=db,
                user_id=user_id,
            )

            barrier.wait(timeout=10)

            application = repo.create(pg_application_payload)

            db.commit()

            return application["id"]

    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(create_application)
        second = executor.submit(create_application)

        first_id = first.result(timeout=30)
        second_id = second.result(timeout=30)

    assert first_id != second_id

    with pg_session_factory() as db:
        companies = db.scalars(
            select(Company).where(Company.name == pg_application_payload.company_name)
        ).all()

        assert len(companies) == 1

        first_app = db.get(Application, first_id)
        second_app = db.get(Application, second_id)

        assert first_app is not None
        assert second_app is not None

        assert first_app.company_id == second_app.company_id
        assert first_app.company_id == companies[0].id
