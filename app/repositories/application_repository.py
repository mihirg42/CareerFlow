from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationStatus,
    ApplicationListQuery,
    ApplicationSortField,
    SortOrder,
)
from app.exceptions import (
    ApplicationNotFoundError,
)
from itertools import count
from datetime import datetime
from zoneinfo import ZoneInfo
from app.repositories.base import BaseApplicationRepository


class InMemoryApplicationRepository(BaseApplicationRepository):
    IST = ZoneInfo("Asia/Kolkata")

    def __init__(self):
        self._applications = {}
        self._company_ids: dict[str, int] = {}
        self._counter = count(start=1)

    def _register_company(self, name: str) -> None:
        # Companies survive application deletion, as in PostgreSQL.
        self._company_ids.setdefault(name, len(self._company_ids) + 1)

    def get_all(self, query: ApplicationListQuery) -> tuple[list[dict], int]:

        applications = list(self._applications.values())

        # Status filter
        if query.status is not None:
            applications = [
                app for app in applications if app["status"] == query.status
            ]

        # Company filter
        if query.company_id is not None:
            applications = [
                app for app in applications
                if self._company_ids[app["company_name"]] == query.company_id
            ]

        # Applied date lower bound
        if query.applied_from is not None:
            applications = [
                app for app in applications if app["applied_date"] >= query.applied_from
            ]

        # Applied date upper bound
        if query.applied_to is not None:
            applications = [
                app for app in applications if app["applied_date"] <= query.applied_to
            ]

        # Case-insensitive literal search
        if query.search is not None:
            search = query.search.lower()

            applications = [
                app
                for app in applications
                if search in app["job_title"].lower()
                or search in app["company_name"].lower()
            ]

        # Count before pagination
        total = len(applications)

        # Sorting
        sort_field = query.sort_by.value
        descending = query.sort_order == SortOrder.DESC

        if query.sort_by == ApplicationSortField.SALARY_EXPECTED:

            non_null = [
                app for app in applications if app["salary_expected"] is not None
            ]

            null = [app for app in applications if app["salary_expected"] is None]

            non_null.sort(
                key=lambda app: (
                    app["salary_expected"],
                    app["id"],
                ),
                reverse=descending,
            )

            null.sort(
                key=lambda app: app["id"],
                reverse=descending,
            )

            applications = non_null + null

        else:
            applications.sort(
                key=lambda app: (
                    app[sort_field],
                    app["id"],
                ),
                reverse=descending,
            )

        # Pagination
        offset = (query.page - 1) * query.page_size

        applications = applications[offset : offset + query.page_size]

        # Return copies to protect repository storage
        return (
            [app.copy() for app in applications],
            total,
        )

    def get_by_id(self, app_id: int) -> dict:
        if app_id in self._applications:
            return dict(self._applications.get(app_id))
        else:
            raise ApplicationNotFoundError(f"Application with ID {app_id} not found")

    def create(self, app1: ApplicationCreate) -> dict:
        app = app1.model_dump()
        self._register_company(app1.company_name)
        app["id"] = next(self._counter)
        app["status"] = ApplicationStatus.APPLIED
        now = datetime.now(self.IST)
        app["created_at"] = now
        app["updated_at"] = now
        self._applications[app["id"]] = app
        return app.copy()

    def update(self, app_id: int, app1: ApplicationUpdate) -> dict:
        if app_id in self._applications:
            app = dict(self._applications.get(app_id))
            app.update(app1.model_dump())
            self._register_company(app1.company_name)
            now = datetime.now(self.IST)
            app["updated_at"] = now

            self._applications[app_id] = app
            return app.copy()
        else:
            raise ApplicationNotFoundError(f"Application with ID {app_id} not found")

    def update_status(self, app_id: int, status: ApplicationStatus) -> dict:
        if app_id in self._applications:
            self._applications[app_id]["status"] = status
            now = datetime.now(self.IST)
            self._applications[app_id]["updated_at"] = now
            return self._applications[app_id].copy()
        else:
            raise ApplicationNotFoundError(f"Application with ID {app_id} not found")

    def delete(self, app_id: int) -> None:
        if app_id in self._applications:
            self._applications.pop(app_id, None)
        else:
            raise ApplicationNotFoundError(f"Application with ID {app_id} not found")
