from datetime import datetime

from sqlalchemy import Integer, DateTime, Identity, text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import ENUM

from app.models.base import Base
from app.schemas.application import ApplicationStatus

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.application import Application


class ApplicationStatusHistory(Base):
    __tablename__ = "application_status_history"
    __table_args__ = (
        Index(
            "ix_application_status_history_application_id",
            "application_id",
        ),
    )
    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    application_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "applications.id", name="fk_history_application", ondelete="CASCADE"
        ),
        nullable=False,
    )
    application: Mapped["Application"] = relationship(back_populates="status_history")
    old_status: Mapped[ApplicationStatus | None] = mapped_column(
        ENUM(
            ApplicationStatus,
            name="application_status",
            create_type=False,
        ),
        nullable=True,
    )
    new_status: Mapped[ApplicationStatus] = mapped_column(
        ENUM(
            ApplicationStatus,
            name="application_status",
            create_type=False,
        ),
        nullable=False,
    )
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP"),
    )
