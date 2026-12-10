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


def _parse_amount(body: dict, problems: list[dict]) -> Decimal | None:
    if "amount" not in body or body["amount"] is None:
        problems.append({"field": "amount", "message": "is required"})
        return None
    try:
        value = to_decimal(body["amount"])
    except ValueError:
        problems.append({"field": "amount", "message": "must be a number"})
        return None
    if value != value.quantize(Decimal("0.01")):
        problems.append({"field": "amount", "message": "must have at most 2 decimal places"})
        return None
    if not MIN_AMOUNT <= value <= MAX_AMOUNT:
        problems.append({"field": "amount", "message": "must be between 10 and 1000 (USD)"})
        return None
    return value.quantize(Decimal("0.01"))
