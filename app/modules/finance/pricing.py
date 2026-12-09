"""Course pricing for one term.

Default rule: USD 200 per course; each complete group of 3 courses costs USD 500. Courses beyond a
complete group are charged per course (4 courses = 500 + 200). Prices come from `fee_rules`.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Price:
    per_course_minor: int
    currency: str
    bundle_size: int | None = None
    bundle_minor: int | None = None


@dataclass(frozen=True)
class Quote:
    course_count: int
    gross_minor: int
    bundle_discount_minor: int
    currency: str

    @property
    def total_minor(self) -> int:
        return self.gross_minor - self.bundle_discount_minor


def quote(course_count: int, price: Price) -> Quote:
    if course_count < 0:
        raise ValueError("course_count must be >= 0")
    gross = course_count * price.per_course_minor
    discount = 0
    if price.bundle_size and price.bundle_minor is not None:
        bundles = course_count // price.bundle_size
        discount = bundles * max(0, price.bundle_size * price.per_course_minor - price.bundle_minor)
    return Quote(course_count, gross, discount, price.currency)


DEFAULT_PRICE = Price(per_course_minor=200_00, currency="USD", bundle_size=3, bundle_minor=500_00)
