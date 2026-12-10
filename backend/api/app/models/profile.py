import uuid
from datetime import datetime

from sqlalchemy import DateTime, FetchedValue, ForeignKey, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Profile(Base):
    """public.profiles — one row per auth user (created by the
    private.create_profile trigger). `role` is the trusted role that
    private.has_role() checks: citizen | contractor | municipal_admin |
    inspector | finance."""

    __tablename__ = "profiles"

    # Same value as auth.users.id (the JWT "sub").
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    display_name: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=FetchedValue()
    )
    phone: Mapped[str | None] = mapped_column(Text)
    role: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=FetchedValue()
    )
    municipality_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("municipalities.id")
    )
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=FetchedValue()
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=FetchedValue()
    )
