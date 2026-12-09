"""Constraints and relationships across identity, academics, admissions and finance."""

import uuid
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from modules.academics.models import (
    Course,
    Programme,
    ProgrammeCourse,
    Registration,
    RegistrationItem,
    Result,
    ResultSource,
    ResultStatus,
    Term,
)
from modules.admissions.models import Application, ApplicationStatus, ApplicationStatusChange
from modules.finance.models import FeeRule, FeeRuleKind, Invoice, InvoiceLine, InvoiceLineKind
from modules.identity.models import Student, User


async def _bcpc(session: AsyncSession) -> Programme:
    p = await session.scalar(select(Programme).where(Programme.code == "BCPC"))
    assert p is not None
    return p


async def _course(session: AsyncSession, code: str) -> Course:
    c = await session.scalar(select(Course).where(Course.code == code))
    assert c is not None
    return c


async def _student(session: AsyncSession, reg_no: str = "LIU-NG-26-0418") -> Student:
    user = User(email=f"{uuid.uuid4().hex}@example.com", first_name="Grace", last_name="Okafor")
    student = Student(user=user, reg_no=reg_no, programme=await _bcpc(session), country_code="NG")
    session.add(student)
    await session.flush()
    return student


def _term(code: str = "2027-SEP") -> Term:
    opens = datetime(2027, 8, 1, tzinfo=UTC)
    return Term(
        code=code,
        name="September term 2027",
        starts_on=date(2027, 9, 13),
        ends_on=date(2027, 12, 17),
        registration_opens_at=opens,
        registration_closes_at=opens + timedelta(days=40),
    )


async def test_student_registration_items_and_results_link_up(session: AsyncSession) -> None:
    student = await _student(session)
    courses = [await _course(session, code) for code in ("CHP 111", "BIB 111", "PSY 111")]
    reg = Registration(student=student, term=_term(), items=[RegistrationItem(course=c) for c in courses])
    session.add(reg)
    await session.flush()
    session.add(
        Result(
            registration_item_id=reg.items[0].id,
            score=Decimal("91.5"),
            letter="A",
            grade_points=Decimal(4),
            source=ResultSource.LECTURER,
        )
    )
    await session.flush()
    session.expunge_all()

    items_of = selectinload(Student.registrations).selectinload(Registration.items)
    loaded = await session.scalar(
        select(Student)
        .where(Student.id == student.id)
        .options(
            items_of.selectinload(RegistrationItem.result).selectinload(Result.band),
            items_of.selectinload(RegistrationItem.course),
            selectinload(Student.programme),
        )
    )
    assert loaded is not None
    assert loaded.programme.code == "BCPC"
    items = {i.course.code: i for i in loaded.registrations[0].items}
    assert set(items) == {"CHP 111", "BIB 111", "PSY 111"}
    result = items["CHP 111"].result
    assert result is not None and result.band is not None
    assert (result.status, result.band.meaning) == (ResultStatus.PROVISIONAL, "Excellent")
    assert items["BIB 111"].result is None


@pytest.mark.parametrize(
    ("make", "constraint"),
    [
        (lambda: Course(code="CHP 111", title="Duplicate", credits=3), "uq_courses_code"),
        (lambda: Course(code="chp111", title="Lowercase", credits=3), "ck_courses_code_format"),
        (lambda: Course(code="XYZ 111", title="No credits", credits=0), "ck_courses_credits_range"),
    ],
)
async def test_course_constraints(session: AsyncSession, make: Callable[[], Course], constraint: str) -> None:
    session.add(make())
    with pytest.raises(IntegrityError, match=constraint):
        await session.flush()


async def test_a_course_sits_once_per_programme(session: AsyncSession) -> None:
    session.add(
        ProgrammeCourse(
            programme_id=(await _bcpc(session)).id,
            course_id=(await _course(session, "CHP 111")).id,
            year=2,
            semester=1,
            sequence=9,
        )
    )
    with pytest.raises(IntegrityError, match="uq_programme_courses_programme_id_course_id"):
        await session.flush()


async def test_one_result_per_registered_course(session: AsyncSession) -> None:
    course, student = await _course(session, "CHP 111"), await _student(session)
    item = RegistrationItem(course=course)
    session.add(Registration(student=student, term=_term(), items=[item]))
    await session.flush()
    session.add(Result(registration_item_id=item.id, source=ResultSource.LMS))
    session.add(Result(registration_item_id=item.id, source=ResultSource.LECTURER))
    with pytest.raises(IntegrityError, match="uq_results_registration_item_id"):
        await session.flush()


async def test_registration_number_format_is_enforced(session: AsyncSession) -> None:
    with pytest.raises(IntegrityError, match="ck_students_reg_no_format"):
        await _student(session, reg_no="LIU-NG-2026-18")


async def test_application_history_and_invoice_relationships(session: AsyncSession) -> None:
    student = await _student(session)
    app = Application(
        applicant=student.user, programme=student.programme, country_code="NG", form={"city": "Abuja"}
    )
    app.history.append(ApplicationStatusChange(from_status=None, to_status=ApplicationStatus.DRAFT))
    app.history.append(
        ApplicationStatusChange(from_status=ApplicationStatus.DRAFT, to_status=ApplicationStatus.SUBMITTED)
    )
    invoice = Invoice(number="INV-27-00001", student=student)
    invoice.lines = [
        InvoiceLine(kind=InvoiceLineKind.COURSE, description="CHP 111", amount_minor=200_00),
        InvoiceLine(
            kind=InvoiceLineKind.BUNDLE_DISCOUNT, description="3-course bundle", amount_minor=-100_00
        ),
    ]
    session.add_all([app, invoice])
    await session.flush()
    assert [h.to_status for h in app.history] == [ApplicationStatus.DRAFT, ApplicationStatus.SUBMITTED]
    assert sum(line.amount_minor for line in invoice.lines) == 100_00


async def test_only_discount_lines_may_be_negative(session: AsyncSession) -> None:
    invoice = Invoice(number="INV-27-00002", student=await _student(session))
    invoice.lines = [InvoiceLine(kind=InvoiceLineKind.COURSE, description="CHP 111", amount_minor=-1)]
    session.add(invoice)
    with pytest.raises(IntegrityError, match="ck_invoice_lines_only_discounts_negative"):
        await session.flush()


async def test_default_fee_rules_are_seeded(session: AsyncSession) -> None:
    rules = {r.kind: r for r in await session.scalars(select(FeeRule).where(FeeRule.country_code.is_(None)))}
    per_course, bundle = rules[FeeRuleKind.PER_COURSE], rules[FeeRuleKind.BUNDLE]
    assert (per_course.amount_minor, per_course.currency) == (200_00, "USD")
    assert (bundle.amount_minor, bundle.bundle_size) == (500_00, 3)
