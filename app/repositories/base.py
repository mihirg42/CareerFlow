from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationStatus,
    ApplicationListQuery,
)
from app.schemas.interview import (
    InterviewCreate,
    InterviewUpdate,
    InterviewStatus,
)
from abc import ABC, abstractmethod


class BaseApplicationRepository(ABC):
    @abstractmethod
    def get_all(self, query: ApplicationListQuery) -> tuple[list[dict], int]: ...

    @abstractmethod
    def get_by_id(self, app_id: int) -> dict: ...

    @abstractmethod
    def create(self, app1: ApplicationCreate) -> dict: ...

    @abstractmethod
    def update(self, app_id: int, app1: ApplicationUpdate) -> dict: ...

    @abstractmethod
    def update_status(self, app_id: int, status: ApplicationStatus) -> dict: ...

    @abstractmethod
    def delete(self, app_id: int) -> None: ...


class BaseInterviewRepository(ABC):
    @abstractmethod
    def get_all(self) -> list[dict]: ...

    @abstractmethod
    def get_by_id(self, interview_id: int) -> dict: ...

    @abstractmethod
    def get_by_application_id(self, app_id: int) -> list[dict]: ...

    @abstractmethod
    def create(self, interview_data: InterviewCreate) -> dict: ...

    @abstractmethod
    def update(self, interview_id: int, interview_data: InterviewUpdate) -> dict: ...

    @abstractmethod
    def update_status(self, interview_id: int, status: InterviewStatus) -> dict: ...

    @abstractmethod
    def delete(self, interview_id: int) -> None: ...

    @abstractmethod
    def delete_by_application_id(self, app_id: int) -> None: ...
