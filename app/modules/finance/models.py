"""Fees: price rules, invoices and payments. Money is integer minor units + ISO currency code.

An invoice's status (unpaid / part-paid / paid) is derived from its lines and payments, never stored.
"""

from __future__ import annotations

import enum
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.models import Base, Timestamps, UUIDPk, str_enum

if TYPE_CHECKING:
    from modules.academics.models import RegistrationItem, Term
    from modules.identity.models import Student


class FeeRuleKind(enum.StrEnum):
    PER_COURSE = "per_course"
    # Each complete group of `bundle_size` courses in one term costs `amount_minor`.
    BUNDLE = "bundle"


class InvoiceLineKind(enum.StrEnum):
    COURSE = "course"
    BUNDLE_DISCOUNT = "bundle_discount"
    ADJUSTMENT = "adjustment"


class PaymentStatus(enum.StrEnum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    REFUNDED = "refunded"


class FeeRule(UUIDPk, Timestamps, Base):
    """A price. The most specific active rule wins: term + country, then term, then country, then default."""

    __tablename__ = "fee_rules"
    __table_args__ = (
        CheckConstraint("amount_minor > 0", name="amount_positive"),
        CheckConstraint("currency ~ '^[A-Z]{3}$'", name="currency_format"),
        CheckConstraint(
            "(kind = 'bundle' AND bundle_size > 1) OR (kind <> 'bundle' AND bundle_size IS NULL)",
            name="bundle_size",
        ),
    )

    kind: Mapped[FeeRuleKind] = mapped_column(str_enum(FeeRuleKind, "fee_rule_kind"))
    amount_minor: Mapped[int] = mapped_column(BigInteger)
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    bundle_size: Mapped[int | None] = mapped_column(SmallInteger)
    country_code: Mapped[str | None] = mapped_column(String(2))
    term_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("terms.id", ondelete="RESTRICT"))
    is_active: Mapped[bool] = mapped_column(default=True)

    term: Mapped[Term | None] = relationship()


class Invoice(UUIDPk, Timestamps, Base):
    __tablename__ = "invoices"
    __table_args__ = (CheckConstraint("currency ~ '^[A-Z]{3}$'", name="currency_format"),)

    number: Mapped[str] = mapped_column(String(32), unique=True)
    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id", ondelete="RESTRICT"), index=True)
    term_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("terms.id", ondelete="RESTRICT"))
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    issued_at: Mapped[datetime | None]
    due_on: Mapped[date | None]

    student: Mapped[Student] = relationship()
    term: Mapped[Term | None] = relationship()
    lines: Mapped[list[InvoiceLine]] = relationship(back_populates="invoice", cascade="all, delete-orphan")
    payments: Mapped[list[Payment]] = relationship(back_populates="invoice")


class InvoiceLine(UUIDPk, Base):
    __tablename__ = "invoice_lines"
    __table_args__ = (
        CheckConstraint("kind = 'bundle_discount' OR amount_minor >= 0", name="only_discounts_negative"),
    )

    invoice_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("invoices.id", ondelete="CASCADE"), index=True)
    kind: Mapped[InvoiceLineKind] = mapped_column(str_enum(InvoiceLineKind, "invoice_line_kind"))
    description: Mapped[str] = mapped_column(String(300))
    amount_minor: Mapped[int] = mapped_column(BigInteger)
    registration_item_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("registration_items.id", ondelete="RESTRICT")
    )

    invoice: Mapped[Invoice] = relationship(back_populates="lines")
    registration_item: Mapped[RegistrationItem | None] = relationship()


class Payment(UUIDPk, Timestamps, Base):
    """A payment through a provider. Amounts are kept in both the paid currency and USD."""

    __tablename__ = "payments"
    __table_args__ = (
        UniqueConstraint("provider", "provider_ref"),
        CheckConstraint("amount_minor > 0", name="amount_positive"),
        CheckConstraint("currency ~ '^[A-Z]{3}$'", name="currency_format"),
    )

    invoice_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("invoices.id", ondelete="RESTRICT"), index=True)
    provider: Mapped[str] = mapped_column(String(32))
    provider_ref: Mapped[str] = mapped_column(String(128))
    amount_minor: Mapped[int] = mapped_column(BigInteger)
    currency: Mapped[str] = mapped_column(String(3))
    usd_amount_minor: Mapped[int] = mapped_column(BigInteger)
    # Units of `currency` per 1 USD, snapshotted at checkout.
    fx_rate: Mapped[Decimal | None] = mapped_column(Numeric(18, 8))
    status: Mapped[PaymentStatus] = mapped_column(
        str_enum(PaymentStatus, "payment_status"), default=PaymentStatus.PENDING
    )
    paid_at: Mapped[datetime | None]

    invoice: Mapped[Invoice] = relationship(back_populates="payments")
