from datetime import datetime
from zoneinfo import ZoneInfo

from app.repositories.base import (
    BaseInterviewRepository,
    BaseApplicationRepository,
)

from app.schemas.interview import (
    InterviewCreate,
    InterviewUpdate,
    InterviewStatus,
    ScheduleInterviewRequest,
)
from app.services.application_service import ApplicationService
from app.schemas.application import ApplicationStatus

from app.exceptions import (
    ApplicationNotEligibleForInterviewError,
    InvalidInterviewStatusTransitionError,
    DuplicateInterviewRoundError,
    InvalidInterviewScheduleError,
)


class InterviewService:

    IST = ZoneInfo("Asia/Kolkata")

    ELIGIBLE_APPLICATION_STATUSES = {
        ApplicationStatus.SHORTLISTED,
        ApplicationStatus.INTERVIEW,
    }

    ALLOWED_TRANSITIONS = {
        InterviewStatus.SCHEDULED: {
            InterviewStatus.SCHEDULED,
            InterviewStatus.COMPLETED,
            InterviewStatus.CANCELLED,
        },
        InterviewStatus.COMPLETED: {
            InterviewStatus.COMPLETED,
        },
        InterviewStatus.CANCELLED: {
            InterviewStatus.CANCELLED,
        },
    }

    def __init__(
        self,
        repository: BaseInterviewRepository,
        application_repository: BaseApplicationRepository,
    ):
        self.repository = repository
        self.application_repository = application_repository

    def get_all(self) -> list[dict]:
        return self.repository.get_all()

    def get_by_id(self, interview_id: int) -> dict:
        return self.repository.get_by_id(interview_id)

    def get_by_application_id(self, app_id: int) -> list[dict]:

        # Verify that the application exists.
        self.application_repository.get_by_id(app_id)

        return self.repository.get_by_application_id(app_id)

    def create(self, interview_data: InterviewCreate) -> dict:

        application = self.application_repository.get_by_id(
            interview_data.application_id
        )

        # Validate application eligibility.
        if application["status"] not in self.ELIGIBLE_APPLICATION_STATUSES:
            raise ApplicationNotEligibleForInterviewError(
                "Application should either be in " "SHORTLISTED or INTERVIEW stage"
            )

        # Validate the scheduled datetime.
        self._validate_schedule(interview_data.scheduled_at)

        # Validate the uniqueness of the round number.
        self._validate_duplicate_round(
            app_id=interview_data.application_id,
            round_number=interview_data.round_number,
        )

        return self.repository.create(interview_data)

    def schedule_interview(
        self,
        app_id: int,
        interview_data: ScheduleInterviewRequest,
    ) -> dict:

        # Convert the request into the existing create schema.
        payload = InterviewCreate(
            application_id=app_id,
            **interview_data.model_dump(),
        )

        # Reuse all existing interview creation validations.
        interview = self.create(payload)

        # Retrieve the parent application.
        application = self.application_repository.get_by_id(app_id)

        # Transition only when necessary.
        if application["status"] == ApplicationStatus.SHORTLISTED:

            application_service = ApplicationService(
                repository=self.application_repository,
                interview_repository=self.repository,
            )

            application = application_service.update_status(
                app_id,
                ApplicationStatus.INTERVIEW,
            )

        return {
            "application": application,
            "interview": interview,
        }

    def update(
        self,
        interview_id: int,
        interview_data: InterviewUpdate,
    ) -> dict:

        existing = self.repository.get_by_id(interview_id)

        # Verify that the parent application still exists.
        self.application_repository.get_by_id(existing["application_id"])

        # Validate the status transition.
        self._validate_status_transition(
            existing["status"],
            interview_data.status,
        )

        # Validate scheduling only if the scheduled time changes.
        if interview_data.scheduled_at != existing["scheduled_at"]:
            self._validate_schedule(interview_data.scheduled_at)

        # Validate the round number, excluding the current interview.
        self._validate_duplicate_round(
            app_id=existing["application_id"],
            round_number=interview_data.round_number,
            exclude_interview_id=interview_id,
        )

        return self.repository.update(interview_id, interview_data)

    def update_status(
        self,
        interview_id: int,
        status: InterviewStatus,
    ) -> dict:

        existing = self.repository.get_by_id(interview_id)

        self.application_repository.get_by_id(existing["application_id"])

        self._validate_status_transition(
            existing["status"],
            status,
        )

        return self.repository.update_status(interview_id, status)

    def delete(self, interview_id: int) -> None:
        self.repository.delete(interview_id)

    def delete_by_application_id(self, app_id: int) -> None:
        self.application_repository.get_by_id(app_id)
        self.repository.delete_by_application_id(app_id)

    def _validate_status_transition(
        self,
        current_status: InterviewStatus,
        new_status: InterviewStatus,
    ) -> None:

        if new_status not in self.ALLOWED_TRANSITIONS[current_status]:
            raise InvalidInterviewStatusTransitionError(
                f"Cannot change interview status from "
                f"{current_status.value} to {new_status.value}"
            )

    def _validate_schedule(
        self,
        scheduled_at: datetime,
    ) -> None:

        now = datetime.now(self.IST)

        if scheduled_at < now:
            raise InvalidInterviewScheduleError(
                "Interview cannot be scheduled in the past"
            )

    def _validate_duplicate_round(
        self,
        app_id: int,
        round_number: int,
        exclude_interview_id: int | None = None,
    ) -> None:

        interviews = self.repository.get_by_application_id(app_id)

        for interview in interviews:

            if interview["id"] == exclude_interview_id:
                continue

            if interview["round_number"] == round_number:
                raise DuplicateInterviewRoundError(
                    f"Interview round {round_number} already exists "
                    f"for application {app_id}"
                )
