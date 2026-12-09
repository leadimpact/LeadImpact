"""Catalogue rules: shaping programmes into curricula by year and semester."""

from collections import defaultdict
from collections.abc import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from modules.academics import repo
from modules.academics.codes import InvalidCourseCode, normalise_course_code
from modules.academics.models import Course, Programme
from modules.academics.schemas import (
    CourseDetail,
    CoursePlacementOut,
    CurriculumCourse,
    CurriculumSemester,
    CurriculumYear,
    ProgrammeDetail,
    ProgrammeSummary,
)


def _summary_fields(p: Programme) -> dict[str, object]:
    return {
        "slug": p.slug,
        "code": p.code,
        "major": p.major.name,
        "major_slug": p.major.slug,
        "college": p.major.college.name,
        "college_slug": p.major.college.slug,
        "level": p.level,
        "award_title": p.award_title,
        "duration_years": p.duration_years,
        "total_credits": p.total_credits,
        "curriculum_published": p.curriculum_published,
    }


def summarise(p: Programme) -> ProgrammeSummary:
    return ProgrammeSummary.model_validate(_summary_fields(p))


def curriculum(p: Programme) -> ProgrammeDetail:
    themes = {y.year: y.theme for y in p.years}
    by_slot: dict[int, dict[int, list[CurriculumCourse]]] = defaultdict(lambda: defaultdict(list))
    for pl in sorted(p.placements, key=lambda x: (x.year, x.semester, x.sequence)):
        by_slot[pl.year][pl.semester].append(
            CurriculumCourse(
                code=pl.course.code, title=pl.course.title, credits=pl.course.credits, is_core=pl.is_core
            )
        )
    years = []
    for year in sorted(by_slot.keys() | themes.keys()):
        semesters = [
            CurriculumSemester(semester=s, credits=sum(c.credits for c in cs), courses=cs)
            for s, cs in sorted(by_slot[year].items())
        ]
        years.append(
            CurriculumYear(
                year=year,
                theme=themes.get(year),
                credits=sum(s.credits for s in semesters),
                semesters=semesters,
            )
        )
    courses = [c for y in years for s in y.semesters for c in s.courses]
    return ProgrammeDetail.model_validate(
        {
            **_summary_fields(p),
            "course_count": len(courses),
            "curriculum_credits": sum(c.credits for c in courses),
            "years": years,
        }
    )


def course_detail(c: Course) -> CourseDetail:
    placements = [
        CoursePlacementOut(
            programme_slug=pl.programme.slug,
            programme_code=pl.programme.code,
            award_title=pl.programme.award_title,
            year=pl.year,
            semester=pl.semester,
        )
        for pl in sorted(c.placements, key=lambda pl: pl.programme.slug)
        if pl.programme.is_active
    ]
    return CourseDetail.model_validate(
        {
            "code": c.code,
            "title": c.title,
            "credits": c.credits,
            "description": c.description,
            "learning_outcomes": c.learning_outcomes,
            "delivery_mode": c.delivery_mode,
            "contact_hours": c.contact_hours,
            "content_status": c.content_status,
            "prerequisites": c.prerequisites,
            "units": c.units,
            "assessments": c.assessments,
            "resources": c.resources,
            "programmes": placements,
        }
    )


async def list_programmes(session: AsyncSession) -> Sequence[ProgrammeSummary]:
    return [summarise(p) for p in await repo.list_programmes(session)]


async def get_programme(session: AsyncSession, slug_or_code: str) -> ProgrammeDetail | None:
    p = await repo.get_programme(session, slug_or_code)
    return curriculum(p) if p else None


async def get_course(session: AsyncSession, raw_code: str) -> CourseDetail | None:
    try:
        code = normalise_course_code(raw_code)
    except InvalidCourseCode:
        return None
    c = await repo.get_course(session, code)
    return course_detail(c) if c else None
