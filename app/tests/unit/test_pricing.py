import pytest

from modules.finance.pricing import DEFAULT_PRICE, Price, quote


@pytest.mark.parametrize(
    ("courses", "total_usd"),
    [(0, 0), (1, 200), (2, 400), (3, 500), (4, 700), (5, 900), (6, 1000), (7, 1200)],
)
def test_default_bundle_rule(courses: int, total_usd: int) -> None:
    assert quote(courses, DEFAULT_PRICE).total_minor == total_usd * 100


def test_discount_is_shown_separately() -> None:
    q = quote(4, DEFAULT_PRICE)
    assert (q.gross_minor, q.bundle_discount_minor, q.currency) == (800_00, 100_00, "USD")


def test_no_bundle_rule_means_per_course_only() -> None:
    assert quote(3, Price(per_course_minor=150_00, currency="USD")).total_minor == 450_00


def test_a_bundle_dearer_than_its_courses_never_adds_cost() -> None:
    assert quote(3, Price(100_00, "USD", bundle_size=3, bundle_minor=500_00)).total_minor == 300_00


def test_negative_count_is_rejected() -> None:
    with pytest.raises(ValueError, match=">= 0"):
        quote(-1, DEFAULT_PRICE)
