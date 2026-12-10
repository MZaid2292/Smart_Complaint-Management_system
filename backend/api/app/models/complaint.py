import uuid
from datetime import datetime

from sqlalchemy import DateTime, FetchedValue, Float, ForeignKey, Integer, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Complaint(Base):
    """public.complaints. On insert the database triggers set reference_code,
    status, category suggestion and priority (civic_process_complaint) and
    flag duplicates (civic_duplicate_check)."""

    __tablename__ = "complaints"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid, primary_key=True, server_default=FetchedValue()
    )
    reference_code: Mapped[str] = mapped_column(
        Text, nullable=False, unique=True, server_default=FetchedValue()
    )
    citizen_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("profiles.id"), nullable=False
    )
    municipality_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("municipalities.id")
    )
    # References public.wards (not mapped in this phase).
    ward_id: Mapped[uuid.UUID | None] = mapped_column(Uuid)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    # pothole | streetlight | garbage | other
    category: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=FetchedValue()
    )
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    approximate_address: Mapped[str | None] = mapped_column(Text)
    # submitted | under_review | verified | rejected | assigned | in_progress |
    # awaiting_inspection | rework_required | resolved | reopened
    status: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=FetchedValue()
    )
    # low | medium | high | critical
    priority: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=FetchedValue()
    )
    priority_score: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=FetchedValue()
    )
    duplicate_of: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("complaints.id")
    )
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=FetchedValue()
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), server_default=FetchedValue()
    )
    suggested_category: Mapped[str | None] = mapped_column(Text)
    classification_method: Mapped[str | None] = mapped_column(
        Text, server_default=FetchedValue()
    )
