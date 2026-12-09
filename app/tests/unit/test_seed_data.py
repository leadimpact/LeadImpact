"""The seeded BCPC curriculum matches the PDF and the public website."""

import re
from pathlib import Path

import pytest

from modules.academics.codes import check_placement
from modules.academics.seed_data import BCPC, MAJORS

COURSES = [(y.year, s, c) for y in BCPC.years for s, sem in enumerate(y.semesters, 1) for c in sem]
WEBSITE_CURRICULA = Path(__file__).resolve().parents[3] / "web" / "src" / "content" / "curricula.ts"


def test_totals_match_the_pdf() -> None:
    assert len(COURSES) == 40
    assert sum(c.credits for *_, c in COURSES) == BCPC.total_credits == 120
    assert len(BCPC.years) == BCPC.duration_years == 4
    for y in BCPC.years:
        for semester in y.semesters:
            assert (len(semester), sum(c.credits for c in semester)) == (5, 15)


def test_codes_are_unique_and_match_their_placement() -> None:
    codes = [c.code for *_, c in COURSES]
    assert len(set(codes)) == len(codes)
    for year, semester, c in COURSES:
        check_placement(c.code, year, semester)


def test_renumbered_course_keeps_its_old_code() -> None:
    cps = next(c for *_, c in COURSES if c.code == "CPS 421")
    assert cps.old_code == "COM 402"


def test_curriculum_belongs_to_a_seeded_major_and_level() -> None:
    levels = {slug: lv for slug, _, _, lv in MAJORS}
    assert BCPC.level in levels[BCPC.major]


@pytest.mark.skipif(not WEBSITE_CURRICULA.exists(), reason="website source not alongside the API")
def test_website_shows_the_same_courses() -> None:
    shown = re.findall(r'c\("([A-Z]{2,4} \d{3})", "([^"]+)"\)', WEBSITE_CURRICULA.read_text())
    assert shown == [(c.code, c.title) for *_, c in COURSES]
