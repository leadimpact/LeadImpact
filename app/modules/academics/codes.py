"""LIU course codes: a subject prefix and three digits, e.g. "CHP 213".

1st digit = year of study, 2nd = semester within the year (1 or 2), 3rd = position in that
subject's series. CHP 213 is Year 2, Semester 1, the third CHP course.
"""

import re
from dataclasses import dataclass

_CODE = re.compile(r"^\s*([A-Za-z]{2,4})[\s_-]*(\d)(\d)(\d)\s*$")


class InvalidCourseCode(ValueError):
    pass


@dataclass(frozen=True)
class CourseCode:
    subject: str
    year: int
    semester: int
    position: int

    def __str__(self) -> str:
        return f"{self.subject} {self.year}{self.semester}{self.position}"


def parse_course_code(raw: str) -> CourseCode:
    """Parse "CHP 213", "chp213" or "CHP-213". Raises InvalidCourseCode."""
    m = _CODE.match(raw)
    if not m:
        raise InvalidCourseCode(f"Not a course code: {raw!r}")
    subject, year, semester, position = m.group(1).upper(), int(m[2]), int(m[3]), int(m[4])
    if year == 0 or semester not in (1, 2) or position == 0:
        raise InvalidCourseCode(f"{raw!r}: year must be 1–9, semester 1 or 2, position 1–9")
    return CourseCode(subject, year, semester, position)


def normalise_course_code(raw: str) -> str:
    return str(parse_course_code(raw))


def check_placement(code: str, year: int, semester: int) -> None:
    """A course must sit in the year and semester its code names."""
    parsed = parse_course_code(code)
    if (parsed.year, parsed.semester) != (year, semester):
        raise InvalidCourseCode(
            f"{code} is a year {parsed.year}, semester {parsed.semester} code but is placed in "
            f"year {year}, semester {semester}"
        )
