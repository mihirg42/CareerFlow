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
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import ENUM

from app.models.base import Base
from app.schemas.application import ApplicationStatus

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.company import Company
    from app.models.interview import Interview
    from app.models.application_status_history import ApplicationStatusHistory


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
        Index(
            "ix_applications_user_id_id",
            "user_id",
            "id",
        ),
        Index(
            "ix_applications_user_id_status",
            "user_id",
            "status",
        ),
        Index(
            "ix_applications_company_id",
            "company_id",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", name="fk_applications_user", ondelete="RESTRICT"),
        nullable=False,
    )
    user: Mapped["User"] = relationship(back_populates="applications")
    company_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("companies.id", name="fk_applications_company", ondelete="RESTRICT"),
        nullable=False,
    )
    company: Mapped["Company"] = relationship(back_populates="applications")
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
    interviews: Mapped[list["Interview"]] = relationship(
        back_populates="application", cascade="all, delete-orphan", passive_deletes=True
    )

    status_history: Mapped[list["ApplicationStatusHistory"]] = relationship(
        back_populates="application", cascade="all, delete-orphan", passive_deletes=True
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
