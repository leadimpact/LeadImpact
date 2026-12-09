from decimal import Decimal

import pytest

from modules.academics.grading import Band, GradedCourse, ScoreOutOfRange, gpa, grade_for
from modules.academics.seed_data import GRADE_SCALE

SCALE = [Band(letter, lo, hi, pts, passes) for letter, lo, hi, pts, _, passes, _ in GRADE_SCALE]


@pytest.mark.parametrize(
    ("score", "letter"),
    [
        ("100", "A"),
        ("90", "A"),
        ("89.99", "B"),
        ("89.5", "B"),
        ("80", "B"),
        ("70", "C"),
        ("69.99", "D"),
        ("60", "D"),
        ("59.99", "F"),
        ("0", "F"),
    ],
)
def test_band_boundaries(score: str, letter: str) -> None:
    assert grade_for(Decimal(score), SCALE).letter == letter


@pytest.mark.parametrize("score", ["-0.01", "100.01"])
def test_rejects_scores_outside_0_to_100(score: str) -> None:
    with pytest.raises(ScoreOutOfRange):
        grade_for(Decimal(score), SCALE)


def test_gpa_is_credit_weighted_and_rounded() -> None:
    courses = [GradedCourse(3, Decimal(4)), GradedCourse(3, Decimal(3)), GradedCourse(1, Decimal(0))]
    assert gpa(courses) == Decimal("3.00")  # 21 / 7
    assert gpa(
        [GradedCourse(3, Decimal(4)), GradedCourse(3, Decimal(3)), GradedCourse(3, Decimal(3))]
    ) == Decimal("3.33")


def test_gpa_is_none_without_graded_credits() -> None:
    assert gpa([]) is None


def test_only_c_and_above_transfer() -> None:
    assert [row[0] for row in GRADE_SCALE if row[6]] == ["A", "B", "C"]
