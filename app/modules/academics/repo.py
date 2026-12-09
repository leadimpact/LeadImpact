"""Catalogue queries."""

from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from modules.academics.models import Course, Major, Programme, ProgrammeCourse


async def list_programmes(session: AsyncSession) -> Sequence[Programme]:
    stmt = (
        select(Programme)
        .join(Programme.major)
        .where(Programme.is_active)
        .options(selectinload(Programme.major).selectinload(Major.college))
        .order_by(Major.name, Programme.level)
    )
    return (await session.scalars(stmt)).all()


async def get_programme(session: AsyncSession, slug_or_code: str) -> Programme | None:
    stmt = (
        select(Programme)
        .where(
            Programme.is_active,
            (Programme.slug == slug_or_code.lower()) | (Programme.code == slug_or_code.upper()),
        )
        .options(
            selectinload(Programme.major).selectinload(Major.college),
            selectinload(Programme.years),
            selectinload(Programme.placements).selectinload(ProgrammeCourse.course),
        )
    )
    return await session.scalar(stmt)


async def get_course(session: AsyncSession, code: str) -> Course | None:
    stmt = (
        select(Course)
        .where(Course.code == code, Course.is_active)
        .options(
            selectinload(Course.prerequisites),
            selectinload(Course.units),
            selectinload(Course.assessments),
            selectinload(Course.resources),
            selectinload(Course.placements).selectinload(ProgrammeCourse.programme),
        )
    )
    return await session.scalar(stmt)
