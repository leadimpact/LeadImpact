"""Public catalogue endpoints for the website (no sign-in)."""

from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.db import get_session
from modules.academics import service
from modules.academics.schemas import CourseDetail, ProgrammeDetail, ProgrammeSummary

router = APIRouter(prefix="/v1/public", tags=["catalogue"])
Session = Annotated[AsyncSession, Depends(get_session)]


@router.get("/programmes")
async def list_programmes(session: Session) -> Sequence[ProgrammeSummary]:
    return await service.list_programmes(session)


@router.get("/programmes/{slug_or_code}")
async def get_programme(slug_or_code: str, session: Session) -> ProgrammeDetail:
    """By slug ("chaplaincy-bachelor") or code ("BCPC"), with the curriculum by year and semester."""
    programme = await service.get_programme(session, slug_or_code)
    if programme is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Programme not found")
    return programme


@router.get("/courses/{code}")
async def get_course(code: str, session: Session) -> CourseDetail:
    """By course code: "CHP 213", "CHP213" or "chp-213"."""
    course = await service.get_course(session, code)
    if course is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Course not found")
    return course
