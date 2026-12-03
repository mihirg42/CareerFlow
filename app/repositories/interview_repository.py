from app.schemas.interview import (
    InterviewCreate,
    InterviewUpdate,
    InterviewStatus,
)
from app.repositories.base import BaseInterviewRepository
from itertools import count
from datetime import datetime
from zoneinfo import ZoneInfo
from app.exceptions import InterviewNotFoundError


class InMemoryInterviewRepository(BaseInterviewRepository):
    IST = ZoneInfo("Asia/Kolkata")

    def __init__(self):
        self._interviews = {}
        self._counter = count(start=1)

    def get_all(self) -> list[dict]:
        return [dict(interview) for interview in self._interviews.values()]

    def get_by_id(self, interview_id: int) -> dict:
        if interview_id in self._interviews:
            return dict(self._interviews.get(interview_id))
        else:
            raise InterviewNotFoundError(f"Interview with ID {interview_id} not found")

    def get_by_application_id(self, app_id: int) -> list[dict]:
        return [
            interview.copy()
            for interview in self._interviews.values()
            if interview["application_id"] == app_id
        ]

    def create(self, interview_data: InterviewCreate) -> dict:
        interview = interview_data.model_dump()
        interview["scheduled_at"] = interview["scheduled_at"].astimezone(self.IST)
        interview["id"] = next(self._counter)
        interview["status"] = InterviewStatus.SCHEDULED
        now = datetime.now(self.IST)
        interview["created_at"] = now
        interview["updated_at"] = now
        self._interviews[interview["id"]] = interview
        return interview.copy()

    def update(self, interview_id: int, interview_data: InterviewUpdate) -> dict:
        if interview_id in self._interviews:
            interview = dict(self._interviews.get(interview_id))
            interview.update(interview_data.model_dump())
            now = datetime.now(self.IST)
            interview["updated_at"] = now
            interview["scheduled_at"] = interview["scheduled_at"].astimezone(self.IST)
            self._interviews[interview_id] = interview
            return interview.copy()
        else:
            raise InterviewNotFoundError(f"Interview with ID {interview_id} not found")

    def update_status(self, interview_id: int, status: InterviewStatus) -> dict:
        if interview_id in self._interviews:
            self._interviews[interview_id]["status"] = status
            now = datetime.now(self.IST)
            self._interviews[interview_id]["updated_at"] = now
            return self._interviews[interview_id].copy()
        else:
            raise InterviewNotFoundError(f"Interview with ID {interview_id} not found")

    def delete(self, interview_id: int) -> None:
        if interview_id in self._interviews:
            self._interviews.pop(interview_id, None)
        else:
            raise InterviewNotFoundError(f"Interview with ID {interview_id} not found")

    def delete_by_application_id(self, app_id: int) -> None:
        ids = []
        for interview in self._interviews.values():
            if interview["application_id"] == app_id:
                ids.append(interview["id"])
        for interview_id in ids:
            self._interviews.pop(interview_id, None)
