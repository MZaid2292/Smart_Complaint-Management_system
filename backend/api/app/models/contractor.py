import uuid
from datetime import datetime

from sqlalchemy import DateTime, FetchedValue, ForeignKey, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Contractor(Base):
    """public.contractors — verification_status: pending | approved | rejected."""

    __tablename__ = "contractors"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, server_default=FetchedValue()
    )
    owner_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("profiles.id"), nullable=False, unique=True
    )
    business_name: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    verification_status: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=FetchedValue()
    )
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=FetchedValue()
    )
    municipality_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("municipalities.id")
    )
