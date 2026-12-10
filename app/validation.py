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


def _parse_id(body: dict, field: str, problems: list[dict]) -> int | None:
    if field not in body or body[field] is None:
        problems.append({"field": field, "message": "is required"})
        return None
    value = body[field]
    if isinstance(value, str) and value.strip().isascii() and value.strip().isdigit():
        value = int(value.strip())
    if isinstance(value, bool) or not isinstance(value, int) or not 0 < value <= MAX_ID:
        problems.append({"field": field, "message": "must be a positive whole number"})
        return None
    return value
