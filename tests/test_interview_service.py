import pytest

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.schemas.application import (
    ApplicationCreate,
    ApplicationStatus,
)

from app.schemas.interview import (
    InterviewCreate,
    InterviewUpdate,
    InterviewStatus,
)

from app.exceptions import (
    ApplicationNotFoundError,
    ApplicationNotEligibleForInterviewError,
    DuplicateInterviewRoundError,
    InvalidInterviewScheduleError,
    InvalidInterviewStatusTransitionError,
)

IST = ZoneInfo("Asia/Kolkata")


@pytest.fixture
def valid_interview_data(eligible_application, interview_data):
    return {
        **interview_data,
        "application_id": eligible_application["id"],
    }


@pytest.fixture
def created_interview(interview_service, valid_interview_data):
    return interview_service.create(InterviewCreate(**valid_interview_data))


def test_create_for_shortlisted_application(interview_service, valid_interview_data):
    result = interview_service.create(InterviewCreate(**valid_interview_data))

    assert result["status"] == InterviewStatus.SCHEDULED
    assert result["application_id"] == (valid_interview_data["application_id"])

    assert interview_service.get_by_id(result["id"]) == result


def test_create_for_interview_stage_application(
    app_service,
    interview_service,
    eligible_application,
    valid_interview_data,
):
    app_service.update_status(
        eligible_application["id"],
        ApplicationStatus.INTERVIEW,
    )

    result = interview_service.create(InterviewCreate(**valid_interview_data))

    assert result["status"] == InterviewStatus.SCHEDULED


def test_create_for_ineligible_application(
    app_service,
    interview_service,
    application_data,
    interview_data,
):
    application = app_service.create(ApplicationCreate(**application_data))

    data = InterviewCreate(
        **{
            **interview_data,
            "application_id": application["id"],
        }
    )

    with pytest.raises(ApplicationNotEligibleForInterviewError):
        interview_service.create(data)

    assert interview_service.get_all() == []


def test_create_for_nonexistent_application(interview_service, interview_data):
    data = InterviewCreate(**{**interview_data, "application_id": 999})

    with pytest.raises(ApplicationNotFoundError):
        interview_service.create(data)

    assert interview_service.get_all() == []


def test_create_with_past_schedule(interview_service, valid_interview_data):
    data = InterviewCreate(
        **{
            **valid_interview_data,
            "scheduled_at": datetime.now(IST) - timedelta(days=1),
        }
    )

    with pytest.raises(InvalidInterviewScheduleError):
        interview_service.create(data)

    assert interview_service.get_all() == []


def test_duplicate_round(
    interview_service,
    created_interview,
    valid_interview_data,
):
    with pytest.raises(DuplicateInterviewRoundError):
        interview_service.create(InterviewCreate(**valid_interview_data))

    assert len(interview_service.get_all()) == 1


def test_same_round_different_applications(
    app_service,
    interview_service,
    application_data,
    valid_interview_data,
    created_interview,
):
    second_application = app_service.create(ApplicationCreate(**application_data))

    app_service.update_status(
        second_application["id"],
        ApplicationStatus.SHORTLISTED,
    )

    second_interview = interview_service.create(
        InterviewCreate(
            **{
                **valid_interview_data,
                "application_id": second_application["id"],
            }
        )
    )

    assert second_interview["round_number"] == created_interview["round_number"]

    assert second_interview["application_id"] != created_interview["application_id"]

    assert len(interview_service.get_all()) == 2


def test_scheduled_to_completed(interview_service, created_interview):
    result = interview_service.update_status(
        created_interview["id"],
        InterviewStatus.COMPLETED,
    )

    assert result["status"] == InterviewStatus.COMPLETED


def test_scheduled_to_cancelled(interview_service, created_interview):
    result = interview_service.update_status(
        created_interview["id"],
        InterviewStatus.CANCELLED,
    )

    assert result["status"] == InterviewStatus.CANCELLED


def test_completed_to_scheduled_invalid(interview_service, created_interview):
    interview_id = created_interview["id"]

    interview_service.update_status(
        interview_id,
        InterviewStatus.COMPLETED,
    )

    with pytest.raises(InvalidInterviewStatusTransitionError):
        interview_service.update_status(
            interview_id,
            InterviewStatus.SCHEDULED,
        )

    assert (
        interview_service.get_by_id(interview_id)["status"] == InterviewStatus.COMPLETED
    )


def test_cancelled_to_scheduled_invalid(interview_service, created_interview):
    interview_id = created_interview["id"]

    interview_service.update_status(
        interview_id,
        InterviewStatus.CANCELLED,
    )

    with pytest.raises(InvalidInterviewStatusTransitionError):
        interview_service.update_status(
            interview_id,
            InterviewStatus.SCHEDULED,
        )

    assert (
        interview_service.get_by_id(interview_id)["status"] == InterviewStatus.CANCELLED
    )


def test_update_without_changing_round(
    interview_service,
    created_interview,
    valid_interview_data,
):
    data = InterviewUpdate(
        **{
            **valid_interview_data,
            "duration_minutes": 90,
            "status": InterviewStatus.SCHEDULED,
        }
    )

    result = interview_service.update(created_interview["id"], data)

    assert result["duration_minutes"] == 90
    assert result["round_number"] == created_interview["round_number"]


def test_update_to_duplicate_round(
    interview_service,
    created_interview,
    valid_interview_data,
):
    second = interview_service.create(
        InterviewCreate(
            **{
                **valid_interview_data,
                "round_number": 2,
            }
        )
    )

    data = InterviewUpdate(
        **{
            **valid_interview_data,
            "round_number": 1,
            "status": InterviewStatus.SCHEDULED,
        }
    )

    with pytest.raises(DuplicateInterviewRoundError):
        interview_service.update(second["id"], data)

    assert interview_service.get_by_id(second["id"])["round_number"] == 2


def test_update_feedback_for_past_interview(
    interview_service,
    int_repository,
    valid_interview_data,
):
    past_date = datetime.now(IST) - timedelta(days=1)

    data = {
        **valid_interview_data,
        "scheduled_at": past_date,
    }

    # Simulate an interview that was previously scheduled
    # and whose scheduled time has now passed.
    created = int_repository.create(InterviewCreate(**data))

    update_data = InterviewUpdate(
        **{
            **data,
            "feedback": "Strong technical knowledge",
            "status": InterviewStatus.COMPLETED,
        }
    )

    result = interview_service.update(created["id"], update_data)

    assert result["scheduled_at"] == past_date
    assert result["feedback"] == "Strong technical knowledge"
    assert result["status"] == InterviewStatus.COMPLETED


def test_cascade_delete_application(
    app_service,
    interview_service,
    application_data,
    eligible_application,
    valid_interview_data,
    created_interview,
):
    interview_service.create(
        InterviewCreate(
            **{
                **valid_interview_data,
                "round_number": 2,
            }
        )
    )

    second_application = app_service.create(ApplicationCreate(**application_data))

    app_service.update_status(
        second_application["id"],
        ApplicationStatus.SHORTLISTED,
    )

    unrelated_interview = interview_service.create(
        InterviewCreate(
            **{
                **valid_interview_data,
                "application_id": second_application["id"],
            }
        )
    )

    app_service.delete(eligible_application["id"])

    with pytest.raises(ApplicationNotFoundError):
        app_service.get_by_id(eligible_application["id"])

    assert interview_service.get_all() == [unrelated_interview]

    assert app_service.get_by_id(second_application["id"])["id"] == (
        second_application["id"]
    )
