"""Admissions: an applicant's application to a programme, its documents and status history.

Flow: draft → submitted → under_review → (interview) → admitted | rejected | waitlisted
→ offer_made → accepted | declined. Accepting creates the student row (identity.Student).
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models import Base, Timestamps, UUIDPk, str_enum

if TYPE_CHECKING:
    from modules.academics.models import Programme
    from modules.identity.models import Staff, Student, User


class ApplicationStatus(enum.StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    INTERVIEW = "interview"
    ADMITTED = "admitted"
    REJECTED = "rejected"
    WAITLISTED = "waitlisted"
    OFFER_MADE = "offer_made"
    ACCEPTED = "accepted"
    DECLINED = "declined"


class Application(UUIDPk, Timestamps, Base):
    __tablename__ = "applications"

    applicant_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), index=True)
    programme_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("programmes.id", ondelete="RESTRICT"), index=True
    )
    country_code: Mapped[str] = mapped_column(String(2), index=True)
    status: Mapped[ApplicationStatus] = mapped_column(
        str_enum(ApplicationStatus, "application_status"), default=ApplicationStatus.DRAFT, index=True
    )
    # The current LIU form's personal, address and education steps (addendum v5 §6).
    form: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    submitted_at: Mapped[datetime | None]
    reviewer_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("staff.id", ondelete="RESTRICT"))
    decided_at: Mapped[datetime | None]
    decided_by_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("staff.id", ondelete="RESTRICT"))
    decision_reason: Mapped[str | None] = mapped_column(Text)
    # Set when the offer is accepted and the registration number issued.
    student_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("students.id", ondelete="RESTRICT"))

    applicant: Mapped[User] = relationship()
    programme: Mapped[Programme] = relationship()
    reviewer: Mapped[Staff | None] = relationship(foreign_keys=[reviewer_id])
    decided_by: Mapped[Staff | None] = relationship(foreign_keys=[decided_by_id])
    student: Mapped[Student | None] = relationship()
    documents: Mapped[list[ApplicationDocument]] = relationship(
        back_populates="application", cascade="all, delete-orphan"
    )
    history: Mapped[list[ApplicationStatusChange]] = relationship(
        back_populates="application",
        order_by="ApplicationStatusChange.changed_at",
        cascade="all, delete-orphan",
    )


class ApplicationDocument(UUIDPk, Timestamps, Base):
    """An uploaded credential. The file lives in private object storage under `storage_key`."""

    __tablename__ = "application_documents"
    __table_args__ = (CheckConstraint("size_bytes > 0 AND size_bytes <= 10485760", name="max_10_mb"),)

    application_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("applications.id", ondelete="CASCADE"))
    kind: Mapped[str] = mapped_column(String(50))
    filename: Mapped[str] = mapped_column(String(255))
    content_type: Mapped[str] = mapped_column(String(100))
    size_bytes: Mapped[int] = mapped_column(Integer)
    storage_key: Mapped[str] = mapped_column(String(500), unique=True)

    application: Mapped[Application] = relationship(back_populates="documents")


class ApplicationStatusChange(UUIDPk, Base):
    __tablename__ = "application_status_history"

    application_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("applications.id", ondelete="CASCADE"), index=True
    )
    from_status: Mapped[ApplicationStatus | None] = mapped_column(str_enum(ApplicationStatus, "from_status"))
    to_status: Mapped[ApplicationStatus] = mapped_column(str_enum(ApplicationStatus, "to_status"))
    changed_by_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    reason: Mapped[str | None] = mapped_column(Text)
    changed_at: Mapped[datetime] = mapped_column(server_default=func.now())

    application: Mapped[Application] = relationship(back_populates="history")
