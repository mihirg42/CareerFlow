from datetime import date, datetime
from enum import Enum
from pydantic import BaseModel, Field, HttpUrl, field_validator


class ApplicationStatus(str, Enum):
    APPLIED = "APPLIED"
    SHORTLISTED = "SHORTLISTED"
    INTERVIEW = "INTERVIEW"
    OFFERED = "OFFERED"
    REJECTED = "REJECTED"
    WITHDRAWN = "WITHDRAWN"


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
