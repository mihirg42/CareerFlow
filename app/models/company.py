from datetime import datetime

from sqlalchemy import (
    Integer,
    Text,
    String,
    CheckConstraint,
    UniqueConstraint,
    DateTime,
    Identity,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.application import Application


class Company(Base):
    __tablename__ = "companies"

    __table_args__ = (
        CheckConstraint(
            "LENGTH(TRIM(name)) > 0",
            name="chk_companies_name",
        ),
        UniqueConstraint(
            "name",
            name="uq_companies_name",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        Identity(always=True),
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    website: Mapped[str | None] = mapped_column(Text)
    applications: Mapped[list["Application"]] = relationship(
        back_populates="company", passive_deletes="all"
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
