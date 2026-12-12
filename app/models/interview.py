from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import ENUM
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.schemas.interview import InterviewStatus, InterviewType

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.application import Application


class Interview(Base):
    __tablename__ = "interviews"
    __table_args__ = (
        UniqueConstraint(
            "application_id", "round_number", name="uq_interviews_application_round"
        ),
        CheckConstraint("round_number > 0", name="chk_interviews_round_number"),
        CheckConstraint("duration_minutes > 0", name="chk_interviews_duration"),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    application_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey(
            "applications.id", name="fk_interviews_application", ondelete="CASCADE"
        ),
        nullable=False,
    )
    application: Mapped["Application"] = relationship(back_populates="interviews")
    round_number: Mapped[int] = mapped_column(Integer, nullable=False)
    interview_type: Mapped[InterviewType] = mapped_column(
        ENUM(InterviewType, name="interview_type", create_type=False),
        nullable=False,
    )
    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    meeting_url: Mapped[str | None] = mapped_column(Text)
    interviewer_name: Mapped[str | None] = mapped_column(Text)
    feedback: Mapped[str | None] = mapped_column(Text)
    status: Mapped[InterviewStatus] = mapped_column(
        ENUM(InterviewStatus, name="interview_status", create_type=False),
        nullable=False,
        server_default=InterviewStatus.SCHEDULED.value,
    )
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
