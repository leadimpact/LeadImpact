"""Grades from scores, and the credit-weighted GPA."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal


@dataclass(frozen=True)
class Band:
    letter: str
    min_score: Decimal
    max_score: Decimal
    grade_points: Decimal
    is_pass: bool


@dataclass(frozen=True)
class GradedCourse:
    credits: int
    grade_points: Decimal


class ScoreOutOfRange(ValueError):
    pass


def grade_for(score: Decimal, scale: Sequence[Band]) -> Band:
    """The band containing `score`. Bands are inclusive and may have gaps of < 1 point (e.g. 89.5)."""
    if not Decimal(0) <= score <= Decimal(100):
        raise ScoreOutOfRange(f"Score {score} is outside 0–100")
    for band in sorted(scale, key=lambda b: b.min_score, reverse=True):
        if score >= band.min_score:
            return band
    raise ScoreOutOfRange(f"No grade band covers {score}")


def gpa(courses: Iterable[GradedCourse]) -> Decimal | None:
    """Credit-weighted grade point average to 2 places; None with no graded credits.

    Pass only published LIU results: transfer credits never count towards the LIU GPA.
    """
    items = list(courses)
    credits = sum(c.credits for c in items)
    if credits == 0:
        return None
    total = sum((c.grade_points * c.credits for c in items), Decimal(0))
    return (total / credits).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
