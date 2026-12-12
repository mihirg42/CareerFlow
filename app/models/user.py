from datetime import datetime

from sqlalchemy import (
    Integer,
    Text,
    String,
    CheckConstraint,
    DateTime,
    Identity,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

from typing import List, TYPE_CHECKING
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.application import Application


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("LENGTH(TRIM(email)) > 0", name="chk_users_email"),
        CheckConstraint("LENGTH(TRIM(full_name)) > 0", name="chk_users_full_name"),
    )

    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    applications: Mapped[list["Application"]] = relationship(
        back_populates="user", passive_deletes="all"
    )
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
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
