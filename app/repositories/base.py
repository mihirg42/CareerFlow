from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationStatus,
)
from abc import ABC, abstractmethod


class BaseApplicationRepository(ABC):
    @abstractmethod
    def get_all(self) -> list[dict]: ...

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
