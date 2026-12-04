import pytest

from datetime import timedelta

from app.schemas.interview import (
    InterviewCreate,
    InterviewUpdate,
    InterviewStatus,
)

from app.exceptions import InterviewNotFoundError


def test_create_interview(int_repository, interview_data):
    data = InterviewCreate(**interview_data)
    result = int_repository.create(data)

    for key, value in data.model_dump().items():
        assert result[key] == value


def test_server_generated_fields(int_repository, interview_data):
    first = int_repository.create(InterviewCreate(**interview_data))

    second = int_repository.create(InterviewCreate(**interview_data))

    assert first["id"] == 1
    assert second["id"] == 2

    assert first["status"] == InterviewStatus.SCHEDULED
    assert first["created_at"] == first["updated_at"]

    for field in ("created_at", "updated_at", "scheduled_at"):
        assert first[field].utcoffset() == timedelta(hours=5, minutes=30)


def test_get_by_id(int_repository, interview_data):
    created = int_repository.create(InterviewCreate(**interview_data))

    result = int_repository.get_by_id(created["id"])

    assert result == created


def test_get_all(int_repository, interview_data):
    assert int_repository.get_all() == []

    first = int_repository.create(InterviewCreate(**interview_data))

    second = int_repository.create(
        InterviewCreate(**{**interview_data, "round_number": 2})
    )

    results = int_repository.get_all()

    assert len(results) == 2
    assert first in results
    assert second in results


def test_get_by_application_id(int_repository, interview_data):
    first = int_repository.create(InterviewCreate(**interview_data))

    second = int_repository.create(
        InterviewCreate(**{**interview_data, "round_number": 2})
    )

    int_repository.create(InterviewCreate(**{**interview_data, "application_id": 2}))

    results = int_repository.get_by_application_id(interview_data["application_id"])

    assert len(results) == 2
    assert first in results
    assert second in results
    assert int_repository.get_by_application_id(999) == []


def test_update_interview(int_repository, interview_data):
    created = int_repository.create(InterviewCreate(**interview_data))

    update_data = InterviewUpdate(
        **{
            **interview_data,
            "duration_minutes": 90,
            "interviewer_name": "Jane Doe",
            "feedback": "Good performance",
            "status": InterviewStatus.COMPLETED,
        }
    )

    result = int_repository.update(created["id"], update_data)

    assert result["id"] == created["id"]
    assert result["application_id"] == created["application_id"]
    assert result["duration_minutes"] == 90
    assert result["interviewer_name"] == "Jane Doe"
    assert result["feedback"] == "Good performance"
    assert result["status"] == InterviewStatus.COMPLETED
    assert result["created_at"] == created["created_at"]
    assert result["updated_at"] >= created["updated_at"]

    assert int_repository.get_by_id(created["id"]) == result


def test_update_interview_status(int_repository, interview_data):
    created = int_repository.create(InterviewCreate(**interview_data))

    result = int_repository.update_status(
        created["id"],
        InterviewStatus.COMPLETED,
    )

    assert result["status"] == InterviewStatus.COMPLETED
    assert result["id"] == created["id"]
    assert result["created_at"] == created["created_at"]
    assert result["updated_at"] >= created["updated_at"]

    assert int_repository.get_by_id(created["id"]) == result


def test_delete_interview(int_repository, interview_data):
    created = int_repository.create(InterviewCreate(**interview_data))

    int_repository.delete(created["id"])

    assert int_repository.get_all() == []

    with pytest.raises(InterviewNotFoundError):
        int_repository.get_by_id(created["id"])


def test_delete_by_application_id(int_repository, interview_data):
    int_repository.create(InterviewCreate(**interview_data))

    int_repository.create(InterviewCreate(**{**interview_data, "round_number": 2}))

    unrelated = int_repository.create(
        InterviewCreate(**{**interview_data, "application_id": 2})
    )

    int_repository.delete_by_application_id(interview_data["application_id"])

    assert int_repository.get_by_application_id(interview_data["application_id"]) == []

    assert int_repository.get_all() == [unrelated]


def test_nonexistent_interview(int_repository, interview_data):
    with pytest.raises(InterviewNotFoundError):
        int_repository.get_by_id(999)

    with pytest.raises(InterviewNotFoundError):
        int_repository.delete(999)

    with pytest.raises(InterviewNotFoundError):
        int_repository.update_status(999, InterviewStatus.COMPLETED)

    update_data = InterviewUpdate(
        **{
            **interview_data,
            "status": InterviewStatus.SCHEDULED,
        }
    )

    with pytest.raises(InterviewNotFoundError):
        int_repository.update(999, update_data)


def test_returned_data_is_copy(int_repository, interview_data):
    created = int_repository.create(InterviewCreate(**interview_data))

    interview_id = created["id"]

    created["duration_minutes"] = 999

    assert (
        int_repository.get_by_id(interview_id)["duration_minutes"]
        == interview_data["duration_minutes"]
    )

    retrieved = int_repository.get_by_id(interview_id)
    retrieved["feedback"] = "Modified externally"

    assert int_repository.get_by_id(interview_id)["feedback"] is None

    results = int_repository.get_all()
    results[0]["round_number"] = 999

    assert int_repository.get_by_id(interview_id)["round_number"] == 1

    results = int_repository.get_by_application_id(interview_data["application_id"])

    results[0]["duration_minutes"] = 999

    assert (
        int_repository.get_by_id(interview_id)["duration_minutes"]
        == interview_data["duration_minutes"]
    )
