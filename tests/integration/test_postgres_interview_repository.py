import pytest

from app.models.user import User

from app.repositories.postgres_interview_repository import (
    PostgresInterviewRepository,
)

from app.schemas.interview import (
    InterviewUpdate,
    InterviewStatus,
)

from app.exceptions import (
    ApplicationNotFoundError,
    InterviewNotFoundError,
    DuplicateInterviewRoundError,
)


def test_create_interview(pg_interview):
    assert pg_interview["id"] > 0
    assert pg_interview["round_number"] == 1

    assert pg_interview["status"] == InterviewStatus.SCHEDULED

    assert pg_interview["created_at"].tzinfo is not None


def test_get_all_interviews(pg_int_repo, pg_interview):
    assert pg_int_repo.get_all() == [pg_interview]


def test_get_interview_by_id(pg_int_repo, pg_interview):
    assert pg_int_repo.get_by_id(pg_interview["id"]) == pg_interview


def test_get_interviews_by_application(
    pg_int_repo,
    pg_interview,
    pg_application,
):
    interviews = pg_int_repo.get_by_application_id(pg_application["id"])

    assert interviews == [pg_interview]


def test_interview_not_found(pg_int_repo):
    with pytest.raises(InterviewNotFoundError):
        pg_int_repo.get_by_id(999999)


def test_update_interview(
    pg_int_repo,
    pg_interview,
    pg_interview_payload,
):
    data = pg_interview_payload.model_dump(exclude={"application_id"})

    data["duration_minutes"] = 90

    result = pg_int_repo.update(
        pg_interview["id"],
        InterviewUpdate(
            **data,
            status=InterviewStatus.SCHEDULED,
        ),
    )

    assert result["duration_minutes"] == 90

    assert result["application_id"] == pg_interview["application_id"]


def test_update_interview_status(
    pg_int_repo,
    pg_interview,
):
    result = pg_int_repo.update_status(
        pg_interview["id"],
        InterviewStatus.COMPLETED,
    )

    assert result["status"] == InterviewStatus.COMPLETED


def test_duplicate_round(
    pg_int_repo,
    pg_interview,
    pg_interview_payload,
):
    with pytest.raises(DuplicateInterviewRoundError):
        pg_int_repo.create(pg_interview_payload)

    # The transaction owner/fixture handles rollback.


def test_delete_interview(pg_int_repo, pg_interview):
    pg_int_repo.delete(pg_interview["id"])

    with pytest.raises(InterviewNotFoundError):
        pg_int_repo.get_by_id(pg_interview["id"])


def test_bulk_delete(
    pg_int_repo,
    pg_interview,
    pg_application,
):
    pg_int_repo.delete_by_application_id(pg_application["id"])

    assert pg_int_repo.get_by_application_id(pg_application["id"]) == []


def test_interview_user_isolation(
    pg_db,
    pg_interview,
    pg_interview_payload,
):
    other_user = User(
        email="other@example.com",
        password_hash="test-only",
        full_name="Other User",
    )

    pg_db.add(other_user)
    pg_db.flush()

    other_repo = PostgresInterviewRepository(
        db=pg_db,
        user_id=other_user.id,
    )

    assert other_repo.get_all() == []
    assert other_repo.get_by_application_id(pg_interview["application_id"]) == []

    with pytest.raises(InterviewNotFoundError):
        other_repo.get_by_id(pg_interview["id"])

    with pytest.raises(InterviewNotFoundError):
        other_repo.delete(pg_interview["id"])

    with pytest.raises(ApplicationNotFoundError):
        other_repo.create(pg_interview_payload)


def test_application_delete_cascades(
    pg_app_repo,
    pg_int_repo,
    pg_application,
    pg_interview,
):
    pg_app_repo.delete(pg_application["id"])

    with pytest.raises(InterviewNotFoundError):
        pg_int_repo.get_by_id(pg_interview["id"])
