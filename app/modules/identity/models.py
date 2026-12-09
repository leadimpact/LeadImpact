"""People: one `users` row per person; students and staff hang off it.

An applicant is a user with no student row. On accepting an offer they get a student row with a
registration number (LIU-{CC}-{YY}-{NNNN}) on the same user, so their history is kept.
"""

from __future__ import annotations

import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models import Base, Timestamps, UUIDPk, str_enum

if TYPE_CHECKING:
    from modules.academics.models import Programme, Registration, Term, TransferCredit


class StudentStatus(enum.StrEnum):
    ACTIVE = "active"
    DEFERRED = "deferred"
    SUSPENDED = "suspended"
    WITHDRAWN = "withdrawn"
    GRADUATED = "graduated"


class User(UUIDPk, Timestamps, Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("email IS NOT NULL OR phone IS NOT NULL", name="email_or_phone"),)

    email: Mapped[str | None] = mapped_column(String(254), unique=True)
    phone: Mapped[str | None] = mapped_column(String(32), unique=True)
    first_name: Mapped[str] = mapped_column(String(100))
    middle_name: Mapped[str | None] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    # Argon2id hash; null until the person sets a password (auth comes in a later phase).
    password_hash: Mapped[str | None] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(default=True)

    student: Mapped[Student | None] = relationship(back_populates="user")
    staff: Mapped[Staff | None] = relationship(back_populates="user")


class Student(UUIDPk, Timestamps, Base):
    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint(r"reg_no ~ '^LIU-[A-Z]{2}-[0-9]{2}-[0-9]{4}$'", name="reg_no_format"),
        CheckConstraint("country_code ~ '^[A-Z]{2}$'", name="country_code_format"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), unique=True)
    reg_no: Mapped[str] = mapped_column(String(16), unique=True)
    programme_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("programmes.id", ondelete="RESTRICT"), index=True
    )
    country_code: Mapped[str] = mapped_column(String(2), index=True)
    admitted_term_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("terms.id", ondelete="RESTRICT"))
    status: Mapped[StudentStatus] = mapped_column(
        str_enum(StudentStatus, "student_status"), default=StudentStatus.ACTIVE
    )

    user: Mapped[User] = relationship(back_populates="student")
    programme: Mapped[Programme] = relationship(back_populates="students")
    admitted_term: Mapped[Term | None] = relationship()
    registrations: Mapped[list[Registration]] = relationship(back_populates="student")
    transfer_credits: Mapped[list[TransferCredit]] = relationship(back_populates="student")


class Staff(UUIDPk, Timestamps, Base):
    __tablename__ = "staff"
    __table_args__ = (CheckConstraint(r"staff_no ~ '^LIU-STF-[0-9]{4}$'", name="staff_no_format"),)

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), unique=True)
    staff_no: Mapped[str] = mapped_column(String(12), unique=True)
    title: Mapped[str | None] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(default=True)

    user: Mapped[User] = relationship(back_populates="staff")
