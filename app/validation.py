"""Validation of the POST /transfers request body.

Hand-written (rather than a pydantic model) so every message is exactly what we
want the caller to read, and so one response can report *all* problems at once.
"""
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from app.errors import ValidationFailed
from app.fees import to_decimal

MIN_AMOUNT = Decimal("10.00")
MAX_AMOUNT = Decimal("1000.00")
MAX_ID = 2**63 - 1  # PostgreSQL BIGINT


@dataclass(frozen=True)
class CreateTransfer:
    customer_id: int
    recipient_id: int
    amount: Decimal
