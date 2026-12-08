from datetime import datetime, date

from sqlalchemy import (
    Integer,
    Text,
    String,
    DateTime,
    Identity,
    text,
    ForeignKey,
    Date,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import ENUM

from app.models.base import Base
from app.schemas.application import ApplicationStatus


class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (
        CheckConstraint(
            "salary_expected >= 0",
            name="chk_applications_salary",
        ),
        CheckConstraint(
            "job_title ~ '[^[:space:]]'",
            name="chk_applications_job_title",
        ),
        CheckConstraint(
            "priority BETWEEN 1 AND 3",
            name="chk_applications_priority",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", name="fk_applications_user", ondelete="RESTRICT"),
        nullable=False,
    )
    company_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("companies.id", name="fk_applications_company", ondelete="RESTRICT"),
        nullable=False,
    )
    job_title: Mapped[str] = mapped_column(String(255), nullable=False)
    job_url: Mapped[str | None] = mapped_column(Text)
    status: Mapped[ApplicationStatus] = mapped_column(
        ENUM(
            ApplicationStatus,
            name="application_status",
            create_type=False,
        ),
        nullable=False,
        server_default=ApplicationStatus.APPLIED.value,
    )
    applied_date: Mapped[date] = mapped_column(Date, nullable=False)
    salary_expected: Mapped[int | None] = mapped_column(Integer)
    priority: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("2"),
    )
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
