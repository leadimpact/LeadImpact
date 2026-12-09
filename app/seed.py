"""Load reference data: colleges, majors, programmes, the BCPC and BCL curricula, the grading scale and fees.

Safe to re-run: rows are matched on their natural keys and updated in place.

    uv run python -m seed
"""

import asyncio
from dataclasses import dataclass

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import models_registry  # noqa: F401  (registers every model before mappers configure)
from core.config import get_settings
from core.db import get_sessionmaker
from core.logging import configure_logging
from modules.academics.codes import check_placement
from modules.academics.models import (
    College,
    Course,
    GradeBand,
    Major,
    Programme,
    ProgrammeCourse,
    ProgrammeYear,
)
from modules.academics.seed_data import COLLEGES, CURRICULA, GRADE_SCALE, MAJORS, SeedCurriculum
from modules.finance.models import FeeRule, FeeRuleKind
from modules.finance.pricing import DEFAULT_PRICE

log = structlog.get_logger()


@dataclass
class SeedReport:
    colleges: int = 0
    majors: int = 0
    programmes: int = 0
    courses: int = 0
    placements: int = 0


async def seed(session: AsyncSession) -> SeedReport:
    report = SeedReport()
    colleges = await _seed_colleges(session, report)
    majors = await _seed_majors(session, colleges, report)
    for cur in CURRICULA:
        await _seed_curriculum(session, majors[cur.major], cur, report)
    await _seed_grade_scale(session)
    await _seed_fee_rules(session)
    await session.commit()
    return report


async def _seed_colleges(session: AsyncSession, report: SeedReport) -> dict[str, College]:
    existing = {c.slug: c for c in await session.scalars(select(College))}
    for order, (slug, name, short) in enumerate(COLLEGES, start=1):
        college = existing.get(slug) or College(slug=slug)
        college.name, college.short_name, college.sort_order = name, short, order
        session.add(college)
        existing[slug] = college
        report.colleges += 1
    await session.flush()
    return existing


async def _seed_majors(
    session: AsyncSession, colleges: dict[str, College], report: SeedReport
) -> dict[str, Major]:
    majors = {m.slug: m for m in await session.scalars(select(Major))}
    programmes = {p.slug: p for p in await session.scalars(select(Programme))}
    for slug, name, college_slug, levels in MAJORS:
        major = majors.get(slug) or Major(slug=slug)
        major.name, major.college = name, colleges[college_slug]
        session.add(major)
        majors[slug] = major
        report.majors += 1
        for level in levels:
            p_slug = f"{slug}-{level.value}"
            programme = programmes.get(p_slug) or Programme(slug=p_slug, level=level)
            programme.major = major
            session.add(programme)
            programmes[p_slug] = programme
            report.programmes += 1
    await session.flush()
    return majors


async def _seed_curriculum(
    session: AsyncSession, major: Major, cur: SeedCurriculum, report: SeedReport
) -> None:
    programme = await session.scalar(
        select(Programme).where(Programme.major_id == major.id, Programme.level == cur.level)
    )
    if programme is None:
        raise LookupError(f"{major.slug} is not offered at {cur.level} level")
    programme.code, programme.award_title = cur.code, cur.award_title
    programme.duration_years, programme.total_credits = cur.duration_years, cur.total_credits
    programme.curriculum_published = True

    years = {
        y.year: y
        for y in await session.scalars(
            select(ProgrammeYear).where(ProgrammeYear.programme_id == programme.id)
        )
    }
    placements = {
        p.course_id: p
        for p in await session.scalars(
            select(ProgrammeCourse).where(ProgrammeCourse.programme_id == programme.id)
        )
    }
    courses = {c.code: c for c in await session.scalars(select(Course))}

    seen_courses = set()
    for y in cur.years:
        year = years.get(y.year) or ProgrammeYear(programme_id=programme.id, year=y.year)
        year.theme = y.theme
        session.add(year)
        for semester, semester_courses in enumerate(y.semesters, start=1):
            for sequence, sc in enumerate(semester_courses, start=1):
                check_placement(sc.code, y.year, semester)
                course = courses.get(sc.code) or Course(code=sc.code)
                # Only catalogue fields: content entered later by staff is never overwritten.
                course.title, course.credits = sc.title, sc.credits
                if sc.old_code is not None:
                    course.old_code = sc.old_code
                if course.description is None:
                    course.description = sc.description
                session.add(course)
                await session.flush()
                courses[sc.code] = course
                report.courses += 1
                placement = placements.get(course.id) or ProgrammeCourse(
                    programme_id=programme.id, course_id=course.id
                )
                placement.year, placement.semester, placement.sequence = y.year, semester, sequence
                session.add(placement)
                seen_courses.add(course.id)
                report.placements += 1
    # Drop placements no longer in the curriculum, then check the published totals.
    for course_id, placement in placements.items():
        if course_id not in seen_courses:
            await session.delete(placement)
    await session.flush()
    credits = sum(c.credits for y in cur.years for s in y.semesters for c in s)
    if credits != cur.total_credits:
        raise ValueError(f"{cur.code}: courses add up to {credits} credits, expected {cur.total_credits}")


async def _seed_grade_scale(session: AsyncSession) -> None:
    for letter, lo, hi, points, meaning, passes, transferable in GRADE_SCALE:
        band = await session.get(GradeBand, letter) or GradeBand(letter=letter)
        band.min_score, band.max_score, band.grade_points = lo, hi, points
        band.meaning, band.is_pass, band.is_transferable = meaning, passes, transferable
        session.add(band)


async def _seed_fee_rules(session: AsyncSession) -> None:
    """The default (no country, no term) rules; overrides are added by the Bursar."""
    defaults = {
        FeeRuleKind.PER_COURSE: (DEFAULT_PRICE.per_course_minor, None),
        FeeRuleKind.BUNDLE: (DEFAULT_PRICE.bundle_minor, DEFAULT_PRICE.bundle_size),
    }
    for kind, (amount, size) in defaults.items():
        assert amount is not None
        rule = await session.scalar(
            select(FeeRule).where(
                FeeRule.kind == kind, FeeRule.country_code.is_(None), FeeRule.term_id.is_(None)
            )
        ) or FeeRule(kind=kind)
        rule.amount_minor, rule.currency, rule.bundle_size = amount, DEFAULT_PRICE.currency, size
        session.add(rule)


async def main() -> None:
    configure_logging(get_settings().env)
    async with get_sessionmaker()() as session:
        report = await seed(session)
    log.info("seeded", **report.__dict__)


if __name__ == "__main__":
    asyncio.run(main())
