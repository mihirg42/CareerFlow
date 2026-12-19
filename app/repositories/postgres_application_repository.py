from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import select, or_, func
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.dialects.postgresql import insert

from app.models.application import Application
from app.models.company import Company
from app.models.application_status_history import (
    ApplicationStatusHistory,
)

from app.repositories.base import BaseApplicationRepository

from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationStatus,
    ApplicationListQuery,
    ApplicationSortField,
    SortOrder,
)

from app.exceptions import ApplicationNotFoundError


class PostgresApplicationRepository(BaseApplicationRepository):

    IST = ZoneInfo("Asia/Kolkata")

    def __init__(self, db: Session, user_id: int):
        self.db = db
        self.user_id = user_id

    def _get_model(
        self,
        app_id: int,
        *,
        populate_existing: bool = False,
    ) -> Application:

        stmt = (
            select(Application)
            .options(
                joinedload(
                    Application.company,
                    innerjoin=True,
                )
            )
            .where(
                Application.id == app_id,
                Application.user_id == self.user_id,
            )
        )

        if populate_existing:
            stmt = stmt.execution_options(populate_existing=True)

        application = self.db.scalars(stmt).one_or_none()

        if application is None:
            raise ApplicationNotFoundError(f"Application with ID {app_id} not found")

        return application

    def _get_or_create_company(
        self,
        company_name: str,
    ) -> Company:

        stmt = (
            insert(Company)
            .values(name=company_name)
            .on_conflict_do_nothing(constraint="uq_companies_name")
            .returning(Company)
        )

        company = self.db.scalars(stmt).one_or_none()

        if company is not None:
            return company

        stmt = select(Company).where(Company.name == company_name)

        return self.db.scalars(stmt).one()

    def _prepare_data(
        self,
        application_data: ApplicationCreate | ApplicationUpdate,
    ) -> dict:

        data = application_data.model_dump()

        company_name = data.pop("company_name")

        company = self._get_or_create_company(company_name)

        data["company"] = company

        if data["job_url"] is not None:
            data["job_url"] = str(data["job_url"])

        return data

    def _to_dict(
        self,
        application: Application,
    ) -> dict:

        return {
            "id": application.id,
            "company_name": application.company.name,
            "job_title": application.job_title,
            "job_url": application.job_url,
            "status": application.status,
            "applied_date": application.applied_date,
            "salary_expected": application.salary_expected,
            "notes": application.notes,
            "created_at": application.created_at.astimezone(self.IST),
            "updated_at": application.updated_at.astimezone(self.IST),
        }

    def _record_status_change(
        self,
        app_id: int,
        old_status: ApplicationStatus | None,
        new_status: ApplicationStatus,
    ) -> None:

        if old_status == new_status:
            return

        history = ApplicationStatusHistory(
            application_id=app_id,
            old_status=old_status,
            new_status=new_status,
        )

        self.db.add(history)
        self.db.flush()

    def get_all(self, query: ApplicationListQuery) -> tuple[list[dict], int]:

        conditions = [Application.user_id == self.user_id]

        if query.status is not None:
            conditions.append(Application.status == query.status)

        if query.company_id is not None:
            conditions.append(Application.company_id == query.company_id)

        if query.applied_from is not None:
            conditions.append(Application.applied_date >= query.applied_from)

        if query.applied_to is not None:
            conditions.append(Application.applied_date <= query.applied_to)

        if query.search is not None:
            conditions.append(
                or_(
                    Application.job_title.icontains(
                        query.search,
                        autoescape=True,
                    ),
                    Application.company.has(
                        Company.name.icontains(
                            query.search,
                            autoescape=True,
                        )
                    ),
                )
            )

        # Count all matching records before pagination.
        count_stmt = select(func.count()).select_from(Application).where(*conditions)

        total = self.db.scalars(count_stmt).one()

        # Retrieve application records.
        stmt = (
            select(Application)
            .options(
                joinedload(
                    Application.company,
                    innerjoin=True,
                )
            )
            .where(*conditions)
        )

        # Dynamic sorting.
        sort_column = getattr(Application, query.sort_by.value)

        if query.sort_order == SortOrder.ASC:
            sort_expression = sort_column.asc()
            tie_breaker = Application.id.asc()
        else:
            sort_expression = sort_column.desc()
            tie_breaker = Application.id.desc()

        if query.sort_by == ApplicationSortField.SALARY_EXPECTED:
            sort_expression = sort_expression.nulls_last()

        stmt = stmt.order_by(sort_expression)

        if query.sort_by != ApplicationSortField.ID:
            stmt = stmt.order_by(tie_breaker)

        # Pagination.
        stmt = stmt.limit(query.page_size).offset(query.page_size * (query.page - 1))

        applications = self.db.scalars(stmt).all()

        return (
            [self._to_dict(application) for application in applications],
            total,
        )

    def get_by_id(self, app_id: int) -> dict:

        application = self._get_model(app_id)

        return self._to_dict(application)

    def create(
        self,
        app1: ApplicationCreate,
    ) -> dict:

        data = self._prepare_data(app1)

        application = Application(
            user_id=self.user_id,
            **data,
        )

        self.db.add(application)
        self.db.flush()

        application = self._get_model(
            application.id,
            populate_existing=True,
        )

        self._record_status_change(
            application.id,
            None,
            application.status,
        )

        return self._to_dict(application)

    def update(
        self,
        app_id: int,
        app1: ApplicationUpdate,
    ) -> dict:

        application = self._get_model(app_id)

        old_status = application.status

        data = self._prepare_data(app1)

        for key, value in data.items():
            setattr(application, key, value)

        application.updated_at = datetime.now(self.IST)

        self.db.flush()

        application = self._get_model(
            app_id,
            populate_existing=True,
        )

        self._record_status_change(
            application.id,
            old_status,
            application.status,
        )

        return self._to_dict(application)

    def update_status(
        self,
        app_id: int,
        status: ApplicationStatus,
    ) -> dict:

        application = self._get_model(app_id)

        old_status = application.status

        application.status = status
        application.updated_at = datetime.now(self.IST)

        self.db.flush()

        application = self._get_model(
            app_id,
            populate_existing=True,
        )

        self._record_status_change(
            application.id,
            old_status,
            application.status,
        )

        return self._to_dict(application)

    def delete(self, app_id: int) -> None:

        application = self._get_model(app_id)

        self.db.delete(application)
        self.db.flush()
