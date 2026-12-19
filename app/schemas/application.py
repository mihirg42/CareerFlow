from datetime import date, datetime
from enum import Enum
from typing import Self
from math import ceil
from pydantic import (
    BaseModel,
    Field,
    HttpUrl,
    field_validator,
    model_validator,
    computed_field,
)


class ApplicationStatus(str, Enum):
    APPLIED = "APPLIED"
    SHORTLISTED = "SHORTLISTED"
    INTERVIEW = "INTERVIEW"
    OFFERED = "OFFERED"
    REJECTED = "REJECTED"
    WITHDRAWN = "WITHDRAWN"


class ApplicationSortField(str, Enum):
    ID = "id"
    APPLIED_DATE = "applied_date"
    CREATED_AT = "created_at"
    UPDATED_AT = "updated_at"
    SALARY_EXPECTED = "salary_expected"


class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"


class ApplicationBase(BaseModel):
    company_name: str = Field(max_length=255)
    job_title: str = Field(max_length=255)
    job_url: HttpUrl | None = None
    applied_date: date
    salary_expected: int | None = Field(default=None, ge=0)
    notes: str | None = None

    @field_validator("company_name", "job_title", mode="before")
    @classmethod
    def validate_non_blank(cls, value):
        if not isinstance(value, str):
            return value

        value = value.strip()

        if not value:
            raise ValueError("Field cannot be blank")

        return value


class ApplicationCreate(ApplicationBase): ...


class ApplicationUpdate(ApplicationBase):
    status: ApplicationStatus


class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus


class ApplicationResponse(ApplicationBase):
    id: int
    status: ApplicationStatus
    created_at: datetime
    updated_at: datetime


class PaginatedApplicationResponse(BaseModel):
    items: list[ApplicationResponse]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    page_size: int = Field(ge=1, le=100)

    @computed_field
    @property
    def total_pages(self) -> int:
        return ceil(self.total / self.page_size)

    @computed_field
    @property
    def has_next(self) -> bool:
        return self.page < self.total_pages

    @computed_field
    @property
    def has_previous(self) -> bool:
        return self.page > 1 and self.total_pages > 0


class ApplicationListQuery(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

    status: ApplicationStatus | None = None
    company_id: int | None = Field(default=None, gt=0)

    applied_from: date | None = None
    applied_to: date | None = None

    search: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    sort_by: ApplicationSortField = ApplicationSortField.ID
    sort_order: SortOrder = SortOrder.ASC

    @field_validator("search", mode="before")
    @classmethod
    def strip_search(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @model_validator(mode="after")
    def validate_date_range(self) -> Self:
        if (
            self.applied_from is not None
            and self.applied_to is not None
            and self.applied_from > self.applied_to
        ):
            raise ValueError("applied_from cannot be after applied_to")

        return self
