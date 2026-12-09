"""Academics: the catalogue (colleges → majors → programmes → curriculum → courses and their content),
terms, course registration, and results.

Relationships:
    College 1─* Major 1─* Programme (one per level) 1─* ProgrammeYear (year theme)
    Programme *─* Course through ProgrammeCourse (year, semester, sequence) — a course can sit in
    several programmes. Course 1─* CourseUnit / CourseAssessment / CourseResource, and *─* Course
    through CoursePrerequisite.
    Student 1─* Registration (one per term) 1─* RegistrationItem (one per course) 1─1 Result.
"""

from __future__ import annotations

import enum
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    ARRAY,
    CheckConstraint,
    Column,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    Table,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models import Base, Timestamps, UUIDPk, str_enum

if TYPE_CHECKING:
    from modules.identity.models import Staff, Student


class Level(enum.StrEnum):
    CERTIFICATE = "certificate"
    DIPLOMA = "diploma"
    ASSOCIATE = "associate"
    BACHELOR = "bachelor"
    MASTER = "master"
    DOCTORATE = "doctorate"


class ContentStatus(enum.StrEnum):
    """How far a course's teaching content has got. Titles alone are `awaiting_content`."""

    AWAITING_CONTENT = "awaiting_content"
    DRAFT = "draft"
    PUBLISHED = "published"


class DeliveryMode(enum.StrEnum):
    ONLINE = "online"
    BLENDED = "blended"
    IN_PERSON = "in_person"
    FIELD_PLACEMENT = "field_placement"


class AssessmentKind(enum.StrEnum):
    ASSIGNMENT = "assignment"
    QUIZ = "quiz"
    EXAM = "exam"
    PROJECT = "project"
    PRESENTATION = "presentation"
    PARTICIPATION = "participation"
    PRACTICUM = "practicum"
    PORTFOLIO = "portfolio"


class ResourceKind(enum.StrEnum):
    BOOK = "book"
    ARTICLE = "article"
    VIDEO = "video"
    AUDIO = "audio"
    WEBSITE = "website"
    OTHER = "other"


class RegistrationStatus(enum.StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class ItemStatus(enum.StrEnum):
    REGISTERED = "registered"
    DROPPED = "dropped"
    WITHDRAWN = "withdrawn"


class ResultStatus(enum.StrEnum):
    """Moodle pulls and lecturer entries are provisional until the Registrar publishes them."""

    PROVISIONAL = "provisional"
    PUBLISHED = "published"
    WITHHELD = "withheld"


class ResultSource(enum.StrEnum):
    LECTURER = "lecturer"
    LMS = "lms"
    IMPORT = "import"


# ── Catalogue ────────────────────────────────────────────────────────────────


class College(UUIDPk, Timestamps, Base):
    __tablename__ = "colleges"

    slug: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    short_name: Mapped[str] = mapped_column(String(100))
    sort_order: Mapped[int] = mapped_column(SmallInteger, default=0)

    majors: Mapped[list[Major]] = relationship(back_populates="college", order_by="Major.name")


class Major(UUIDPk, Timestamps, Base):
    """A subject students can major in, e.g. Chaplaincy. Offered at one or more levels."""

    __tablename__ = "majors"

    slug: Mapped[str] = mapped_column(String(64), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    college_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("colleges.id", ondelete="RESTRICT"), index=True)

    college: Mapped[College] = relationship(back_populates="majors")
    programmes: Mapped[list[Programme]] = relationship(back_populates="major")


class Programme(UUIDPk, Timestamps, Base):
    """A major at one level, e.g. Chaplaincy × Bachelor = BCPC."""

    __tablename__ = "programmes"
    __table_args__ = (
        UniqueConstraint("major_id", "level"),
        CheckConstraint("duration_years IS NULL OR duration_years > 0", name="duration_positive"),
        CheckConstraint("total_credits IS NULL OR total_credits > 0", name="credits_positive"),
    )

    slug: Mapped[str] = mapped_column(String(100), unique=True)  # "{major}-{level}"
    # LIU's programme code, e.g. "BCPC"; null until LIU assigns one.
    code: Mapped[str | None] = mapped_column(String(16), unique=True)
    major_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("majors.id", ondelete="RESTRICT"))
    level: Mapped[Level] = mapped_column(str_enum(Level, "level"))
    award_title: Mapped[str | None] = mapped_column(String(200))
    duration_years: Mapped[int | None] = mapped_column(SmallInteger)
    total_credits: Mapped[int | None] = mapped_column(SmallInteger)
    # True once LIU has published the full curriculum for this programme.
    curriculum_published: Mapped[bool] = mapped_column(default=False)
    is_active: Mapped[bool] = mapped_column(default=True)

    major: Mapped[Major] = relationship(back_populates="programmes")
    years: Mapped[list[ProgrammeYear]] = relationship(
        back_populates="programme", order_by="ProgrammeYear.year", cascade="all, delete-orphan"
    )
    placements: Mapped[list[ProgrammeCourse]] = relationship(
        back_populates="programme",
        order_by="(ProgrammeCourse.year, ProgrammeCourse.semester, ProgrammeCourse.sequence)",
        cascade="all, delete-orphan",
    )
    students: Mapped[list[Student]] = relationship(back_populates="programme")


class ProgrammeYear(UUIDPk, Base):
    __tablename__ = "programme_years"
    __table_args__ = (
        UniqueConstraint("programme_id", "year"),
        CheckConstraint("year BETWEEN 1 AND 9", name="year_range"),
    )

    programme_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("programmes.id", ondelete="CASCADE"))
    year: Mapped[int] = mapped_column(SmallInteger)
    theme: Mapped[str] = mapped_column(String(200))

    programme: Mapped[Programme] = relationship(back_populates="years")


course_prerequisites = Table(
    "course_prerequisites",
    Base.metadata,
    Column("course_id", ForeignKey("courses.id", ondelete="CASCADE"), primary_key=True),
    Column("prerequisite_id", ForeignKey("courses.id", ondelete="RESTRICT"), primary_key=True),
    CheckConstraint("course_id <> prerequisite_id", name="not_self"),
)


class Course(UUIDPk, Timestamps, Base):
    """A course and everything taught in it. Codes look like "CHP 213" (see modules/academics/codes.py)."""

    __tablename__ = "courses"
    __table_args__ = (
        CheckConstraint(r"code ~ '^[A-Z]{2,4} [0-9]{3}$'", name="code_format"),
        CheckConstraint("credits > 0 AND credits <= 12", name="credits_range"),
    )

    code: Mapped[str] = mapped_column(String(8), unique=True)
    # Code before the 2026 renumbering (e.g. "CHP 101"), kept for transcripts and imports.
    old_code: Mapped[str | None] = mapped_column(String(8), index=True)
    title: Mapped[str] = mapped_column(String(200))
    credits: Mapped[int] = mapped_column(SmallInteger)

    # Content: empty until LIU supplies it.
    description: Mapped[str | None] = mapped_column(Text)
    learning_outcomes: Mapped[list[str]] = mapped_column(
        ARRAY(Text), server_default=text("'{}'"), default=list
    )
    delivery_mode: Mapped[DeliveryMode | None] = mapped_column(str_enum(DeliveryMode, "delivery_mode"))
    contact_hours: Mapped[int | None] = mapped_column(SmallInteger)
    content_status: Mapped[ContentStatus] = mapped_column(
        str_enum(ContentStatus, "content_status"), default=ContentStatus.AWAITING_CONTENT
    )
    is_active: Mapped[bool] = mapped_column(default=True)

    prerequisites: Mapped[list[Course]] = relationship(
        secondary=course_prerequisites,
        primaryjoin=lambda: Course.id == course_prerequisites.c.course_id,
        secondaryjoin=lambda: Course.id == course_prerequisites.c.prerequisite_id,
        order_by=lambda: Course.code,
    )
    units: Mapped[list[CourseUnit]] = relationship(
        back_populates="course", order_by="CourseUnit.position", cascade="all, delete-orphan"
    )
    assessments: Mapped[list[CourseAssessment]] = relationship(
        back_populates="course", order_by="CourseAssessment.position", cascade="all, delete-orphan"
    )
    resources: Mapped[list[CourseResource]] = relationship(
        back_populates="course", order_by="CourseResource.position", cascade="all, delete-orphan"
    )
    placements: Mapped[list[ProgrammeCourse]] = relationship(back_populates="course")


class CourseUnit(UUIDPk, Base):
    """One unit or week of a course outline."""

    __tablename__ = "course_units"
    __table_args__ = (UniqueConstraint("course_id", "position"),)

    course_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"))
    position: Mapped[int] = mapped_column(SmallInteger)
    week: Mapped[int | None] = mapped_column(SmallInteger)
    title: Mapped[str] = mapped_column(String(200))
    summary: Mapped[str | None] = mapped_column(Text)
    topics: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default=text("'{}'"), default=list)

    course: Mapped[Course] = relationship(back_populates="units")


class CourseAssessment(UUIDPk, Base):
    """A graded component. Weights of a published course total 100 (checked in the service)."""

    __tablename__ = "course_assessments"
    __table_args__ = (
        UniqueConstraint("course_id", "position"),
        CheckConstraint("weight_percent > 0 AND weight_percent <= 100", name="weight_range"),
    )

    course_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"))
    position: Mapped[int] = mapped_column(SmallInteger)
    name: Mapped[str] = mapped_column(String(200))
    kind: Mapped[AssessmentKind] = mapped_column(str_enum(AssessmentKind, "assessment_kind"))
    weight_percent: Mapped[int] = mapped_column(SmallInteger)
    description: Mapped[str | None] = mapped_column(Text)

    course: Mapped[Course] = relationship(back_populates="assessments")


class CourseResource(UUIDPk, Base):
    """Reading list and other materials."""

    __tablename__ = "course_resources"
    __table_args__ = (UniqueConstraint("course_id", "position"),)

    course_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"))
    position: Mapped[int] = mapped_column(SmallInteger)
    kind: Mapped[ResourceKind] = mapped_column(str_enum(ResourceKind, "resource_kind"))
    title: Mapped[str] = mapped_column(String(300))
    author: Mapped[str | None] = mapped_column(String(300))
    url: Mapped[str | None] = mapped_column(String(2048))
    is_required: Mapped[bool] = mapped_column(default=False)

    course: Mapped[Course] = relationship(back_populates="resources")


class ProgrammeCourse(UUIDPk, Base):
    """Where a course sits in a programme's curriculum."""

    __tablename__ = "programme_courses"
    __table_args__ = (
        UniqueConstraint("programme_id", "course_id"),
        UniqueConstraint("programme_id", "year", "semester", "sequence"),
        CheckConstraint("year BETWEEN 1 AND 9", name="year_range"),
        CheckConstraint("semester IN (1, 2)", name="semester_range"),
        CheckConstraint("sequence > 0", name="sequence_positive"),
    )

    programme_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("programmes.id", ondelete="CASCADE"))
    course_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("courses.id", ondelete="RESTRICT"), index=True)
    year: Mapped[int] = mapped_column(SmallInteger)
    semester: Mapped[int] = mapped_column(SmallInteger)
    sequence: Mapped[int] = mapped_column(SmallInteger)
    is_core: Mapped[bool] = mapped_column(default=True)

    programme: Mapped[Programme] = relationship(back_populates="placements")
    course: Mapped[Course] = relationship(back_populates="placements")


# ── Terms and registration ───────────────────────────────────────────────────


class Term(UUIDPk, Timestamps, Base):
    """A teaching period students register for (e.g. "September term 2027")."""

    __tablename__ = "terms"
    __table_args__ = (
        CheckConstraint("ends_on >= starts_on", name="dates_ordered"),
        CheckConstraint("registration_closes_at > registration_opens_at", name="registration_window"),
        CheckConstraint("credit_limit > 0", name="credit_limit_positive"),
    )

    code: Mapped[str] = mapped_column(String(32), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    starts_on: Mapped[date]
    ends_on: Mapped[date]
    registration_opens_at: Mapped[datetime]
    registration_closes_at: Mapped[datetime]
    credit_limit: Mapped[int] = mapped_column(SmallInteger, default=15)
    # Registrations need Registrar approval before they count.
    requires_approval: Mapped[bool] = mapped_column(default=False)


class Registration(UUIDPk, Timestamps, Base):
    """A student's course registration for one term."""

    __tablename__ = "registrations"
    __table_args__ = (UniqueConstraint("student_id", "term_id"),)

    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id", ondelete="RESTRICT"))
    term_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("terms.id", ondelete="RESTRICT"), index=True)
    status: Mapped[RegistrationStatus] = mapped_column(
        str_enum(RegistrationStatus, "registration_status"), default=RegistrationStatus.DRAFT
    )
    submitted_at: Mapped[datetime | None]
    decided_at: Mapped[datetime | None]
    decided_by_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("staff.id", ondelete="RESTRICT"))
    # Printed on the registration slip so it can be checked.
    verification_code: Mapped[str | None] = mapped_column(String(16), unique=True)

    student: Mapped[Student] = relationship(back_populates="registrations")
    term: Mapped[Term] = relationship()
    decided_by: Mapped[Staff | None] = relationship()
    items: Mapped[list[RegistrationItem]] = relationship(
        back_populates="registration", cascade="all, delete-orphan"
    )


class RegistrationItem(UUIDPk, Timestamps, Base):
    __tablename__ = "registration_items"
    __table_args__ = (UniqueConstraint("registration_id", "course_id"),)

    registration_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("registrations.id", ondelete="CASCADE"))
    course_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("courses.id", ondelete="RESTRICT"), index=True)
    status: Mapped[ItemStatus] = mapped_column(
        str_enum(ItemStatus, "item_status"), default=ItemStatus.REGISTERED
    )

    registration: Mapped[Registration] = relationship(back_populates="items")
    course: Mapped[Course] = relationship()
    result: Mapped[Result | None] = relationship(back_populates="item", cascade="all, delete-orphan")


# ── Results and grades ───────────────────────────────────────────────────────


class GradeBand(Base):
    """One row of the grading scale (A 90–100 = 4.0 …). Read by the grading service."""

    __tablename__ = "grade_scale"
    __table_args__ = (
        CheckConstraint("min_score >= 0 AND max_score <= 100 AND min_score <= max_score", name="score_range"),
        CheckConstraint("grade_points >= 0 AND grade_points <= 4", name="points_range"),
    )

    letter: Mapped[str] = mapped_column(String(2), primary_key=True)
    min_score: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    max_score: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    grade_points: Mapped[Decimal] = mapped_column(Numeric(3, 2))
    meaning: Mapped[str] = mapped_column(String(100))
    is_pass: Mapped[bool]
    # Lowest grade accepted for credit transfer is C.
    is_transferable: Mapped[bool]


class Result(UUIDPk, Timestamps, Base):
    """The grade for one registered course. Letter and points come from the score via academics.grading."""

    __tablename__ = "results"
    __table_args__ = (CheckConstraint("score IS NULL OR (score >= 0 AND score <= 100)", name="score_range"),)

    registration_item_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("registration_items.id", ondelete="CASCADE"), unique=True
    )
    score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    letter: Mapped[str | None] = mapped_column(ForeignKey("grade_scale.letter", ondelete="RESTRICT"))
    grade_points: Mapped[Decimal | None] = mapped_column(Numeric(3, 2))
    status: Mapped[ResultStatus] = mapped_column(
        str_enum(ResultStatus, "result_status"), default=ResultStatus.PROVISIONAL
    )
    source: Mapped[ResultSource] = mapped_column(str_enum(ResultSource, "result_source"))
    entered_by_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("staff.id", ondelete="RESTRICT"))
    published_by_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("staff.id", ondelete="RESTRICT"))
    published_at: Mapped[datetime | None]

    item: Mapped[RegistrationItem] = relationship(back_populates="result")
    band: Mapped[GradeBand | None] = relationship()


class TransferCredit(UUIDPk, Timestamps, Base):
    """Credit accepted from another institution. Counts towards credits, never towards the LIU GPA."""

    __tablename__ = "transfer_credits"
    __table_args__ = (CheckConstraint("credits > 0", name="credits_positive"),)

    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"), index=True)
    # The LIU course it counts as, if any.
    course_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("courses.id", ondelete="RESTRICT"))
    institution: Mapped[str] = mapped_column(String(200))
    external_course: Mapped[str] = mapped_column(String(200))
    external_grade: Mapped[str] = mapped_column(String(8))
    credits: Mapped[int] = mapped_column(SmallInteger)
    approved_by_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("staff.id", ondelete="RESTRICT"))

    student: Mapped[Student] = relationship(back_populates="transfer_credits")
    course: Mapped[Course | None] = relationship()
