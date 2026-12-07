from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.interview import Interview
from app.models.application import Application
from app.exceptions import ApplicationNotFoundError
from app.repositories.base import BaseInterviewRepository
from app.schemas.interview import (
    InterviewCreate,
    InterviewUpdate,
    InterviewStatus,
)
from app.exceptions import (
    InterviewNotFoundError,
    DuplicateInterviewRoundError,
)


class PostgresInterviewRepository(BaseInterviewRepository):

    IST = ZoneInfo("Asia/Kolkata")

    def __init__(self, db: Session, user_id: int):
        self.db = db
        self.user_id = user_id

    def _to_dict(self, interview: Interview) -> dict:
        return {
            "id": interview.id,
            "application_id": interview.application_id,
            "round_number": interview.round_number,
            "interview_type": interview.interview_type,
            "scheduled_at": interview.scheduled_at.astimezone(self.IST),
            "duration_minutes": interview.duration_minutes,
            "meeting_url": interview.meeting_url,
            "interviewer_name": interview.interviewer_name,
            "feedback": interview.feedback,
            "status": interview.status,
            "created_at": interview.created_at.astimezone(self.IST),
            "updated_at": interview.updated_at.astimezone(self.IST),
        }

    def _get_model(self, interview_id: int) -> Interview:
        stmt = select(Interview).where(
            Interview.id == interview_id,
            Interview.application_id.in_(self._owned_applications()),
        )

        interview = self.db.scalars(stmt).one_or_none()

        if interview is None:
            raise InterviewNotFoundError(f"Interview with ID {interview_id} not found")

        return interview

    def _prepare_data(
        self,
        interview_data: InterviewCreate | InterviewUpdate,
    ) -> dict:
        data = interview_data.model_dump()

        data["scheduled_at"] = data["scheduled_at"].astimezone(self.IST)

        if data["meeting_url"] is not None:
            data["meeting_url"] = str(data["meeting_url"])

        return data

    def _owned_applications(self):
        return select(Application.id).where(Application.user_id == self.user_id)

    def _verify_application(self, app_id: int) -> None:
        stmt = select(Application.id).where(
            Application.id == app_id,
            Application.user_id == self.user_id,
        )

        if self.db.scalars(stmt).one_or_none() is None:
            raise ApplicationNotFoundError(f"Application with ID {app_id} not found")

    def _flush(self) -> None:
        try:
            self.db.flush()

        except IntegrityError as exc:
            constraint_name = getattr(
                getattr(exc.orig, "diag", None),
                "constraint_name",
                None,
            )

            if constraint_name == "uq_interviews_application_round":
                raise DuplicateInterviewRoundError(
                    "Interview round already exists for this application"
                ) from exc

            raise

    def get_all(self) -> list[dict]:
        stmt = (
            select(Interview)
            .where(Interview.application_id.in_(self._owned_applications()))
            .order_by(Interview.id)
        )

        interviews = self.db.scalars(stmt).all()

        return [self._to_dict(interview) for interview in interviews]

    def get_by_id(self, interview_id: int) -> dict:
        interview = self._get_model(interview_id)

        return self._to_dict(interview)

    def get_by_application_id(self, app_id: int) -> list[dict]:
        stmt = (
            select(Interview)
            .where(
                Interview.application_id == app_id,
                Interview.application_id.in_(self._owned_applications()),
            )
            .order_by(Interview.id)
        )

        interviews = self.db.scalars(stmt).all()

        return [self._to_dict(interview) for interview in interviews]

    def create(self, interview_data: InterviewCreate) -> dict:
        self._verify_application(interview_data.application_id)

        data = self._prepare_data(interview_data)

        interview = Interview(**data)

        self.db.add(interview)
        self._flush()
        self.db.refresh(interview)

        return self._to_dict(interview)

    def update(
        self,
        interview_id: int,
        interview_data: InterviewUpdate,
    ) -> dict:
        interview = self._get_model(interview_id)

        data = self._prepare_data(interview_data)

        for key, value in data.items():
            setattr(interview, key, value)

        interview.updated_at = datetime.now(self.IST)

        self._flush()

        self.db.refresh(interview)

        return self._to_dict(interview)

    def update_status(
        self,
        interview_id: int,
        status: InterviewStatus,
    ) -> dict:
        interview = self._get_model(interview_id)

        interview.status = status
        interview.updated_at = datetime.now(self.IST)

        self._flush()

        self.db.refresh(interview)

        return self._to_dict(interview)

    def delete(self, interview_id: int) -> None:
        interview = self._get_model(interview_id)

        self.db.delete(interview)

        self._flush()

    def delete_by_application_id(self, app_id: int) -> None:
        stmt = delete(Interview).where(
            Interview.application_id == app_id,
            Interview.application_id.in_(self._owned_applications()),
        )

        self.db.execute(stmt)
        self._flush()
