"""The seeded curricula match LIU's PDFs and the public website."""

import re
from pathlib import Path

import pytest

from modules.academics.codes import check_placement
from modules.academics.seed_data import BCL, BCPC, CURRICULA, MAJORS, SeedCourse, SeedCurriculum

WEBSITE_CURRICULA = Path(__file__).resolve().parents[3] / "web" / "src" / "content" / "curricula.ts"


def courses(cur: SeedCurriculum) -> list[tuple[int, int, SeedCourse]]:
    return [(y.year, s, c) for y in cur.years for s, sem in enumerate(y.semesters, 1) for c in sem]


@pytest.mark.parametrize(
    ("cur", "count", "per_semester"),
    [(BCPC, 40, [5] * 8), (BCL, 39, [5, 5, 5, 5, 5, 5, 5, 4])],
    ids=["BCPC", "BCL"],
)
def test_totals_match_the_pdf(cur: SeedCurriculum, count: int, per_semester: list[int]) -> None:
    assert len(courses(cur)) == count
    assert sum(c.credits for *_, c in courses(cur)) == cur.total_credits == 120
    assert len(cur.years) == cur.duration_years == 4
    semesters = [sem for y in cur.years for sem in y.semesters]
    assert [len(sem) for sem in semesters] == per_semester
    assert {sum(c.credits for c in sem) for sem in semesters} == {15}


@pytest.mark.parametrize("cur", CURRICULA, ids=lambda c: c.code)
def test_codes_are_unique_and_match_their_placement(cur: SeedCurriculum) -> None:
    codes = [c.code for *_, c in courses(cur)]
    assert len(set(codes)) == len(codes)
    for year, semester, c in courses(cur):
        check_placement(c.code, year, semester)


def test_renumbered_course_keeps_its_old_code() -> None:
    cps = next(c for *_, c in courses(BCPC) if c.code == "CPS 421")
    assert cps.old_code == "COM 402"


def test_shared_courses_are_identical_and_placed_alike() -> None:
    bcpc = {c.code: (y, s, c) for y, s, c in courses(BCPC)}
    shared = [(y, s, c) for y, s, c in courses(BCL) if c.code in bcpc]
    assert [c.code for *_, c in shared] == ["BIB 111", "SFM 111", "COM 111", "PSY 111", "BIB 122"]
    for y, s, c in shared:
        by, bs, b = bcpc[c.code]
        assert (y, s, c.title, c.credits) == (by, bs, b.title, b.credits)
        assert c.old_code is None  # BCPC's old code stands for the shared course row


def test_capstone_carries_six_credits() -> None:
    assert [c.code for *_, c in courses(BCL) if c.credits != 3] == ["RES 422"]


@pytest.mark.parametrize("cur", CURRICULA, ids=lambda c: c.code)
def test_curriculum_belongs_to_a_seeded_major_and_level(cur: SeedCurriculum) -> None:
    levels = {slug: lv for slug, _, _, lv in MAJORS}
    assert cur.level in levels[cur.major]


@pytest.mark.skipif(not WEBSITE_CURRICULA.exists(), reason="website source not alongside the API")
def test_website_shows_the_same_courses() -> None:
    source = WEBSITE_CURRICULA.read_text()
    shown = re.findall(r'\b[cd]\(\s*"([A-Z]{2,4} \d{3})",\s*"([^"]+)"', source)
    assert shown == [(c.code, c.title) for cur in CURRICULA for *_, c in courses(cur)]
    for *_, c in courses(BCL):
        assert c.description is not None and c.description in source
