import pytest

from modules.academics.codes import (
    CourseCode,
    InvalidCourseCode,
    check_placement,
    normalise_course_code,
    parse_course_code,
)


def test_reads_year_semester_and_position() -> None:
    assert parse_course_code("CHP 213") == CourseCode("CHP", year=2, semester=1, position=3)


@pytest.mark.parametrize("raw", ["chp213", "CHP-213", " chp_213 ", "Chp 213"])
def test_normalises_spacing_and_case(raw: str) -> None:
    assert normalise_course_code(raw) == "CHP 213"


@pytest.mark.parametrize(
    "raw", ["", "CHP", "CHP 21", "CHP 2134", "C 213", "CHP 231", "CHP 013", "CHP 210", "12 345"]
)
def test_rejects_malformed_codes(raw: str) -> None:
    with pytest.raises(InvalidCourseCode):
        parse_course_code(raw)


def test_placement_must_match_the_code() -> None:
    check_placement("CFE 324", year=3, semester=2)
    with pytest.raises(InvalidCourseCode, match="year 3, semester 2 code"):
        check_placement("CFE 324", year=3, semester=1)
