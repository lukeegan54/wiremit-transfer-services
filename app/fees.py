"""Fee calculation for transfers.

Rule: the fee is 3% of the amount, never less than USD 2.00, rounded half-up
to whole cents. The customer pays amount + fee.

The original function this replaces had five problems:

1. ``amount * 0.3`` charged 30%, not 3%.
2. ``fee == 2`` compared instead of assigning, so the minimum fee was never applied.
3. ``round(fee)`` rounded to whole dollars instead of cents.
4. ``round()`` uses banker's rounding (2.5 -> 2), not the half-up rounding money needs.
5. It used binary floats, which cannot represent most cents exactly.
"""
from decimal import ROUND_HALF_UP, Decimal

FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")


def to_decimal(amount) -> Decimal:
    """Convert int, str, float or Decimal to a finite, positive Decimal.

    Floats go through ``str()`` first so 66.67 stays 66.67 instead of becoming
    66.6700000000000017... Raises ValueError for anything else.
    """
    if isinstance(amount, bool) or not isinstance(amount, (int, float, str, Decimal)):
        raise ValueError(f"amount must be a number, got {type(amount).__name__}")
    try:
        value = Decimal(str(amount).strip()) if not isinstance(amount, Decimal) else amount
    except ArithmeticError as exc:  # decimal.InvalidOperation
        raise ValueError(f"amount is not a valid number: {amount!r}") from exc
    if not value.is_finite():
        raise ValueError("amount must be a finite number")
    if value <= 0:
        raise ValueError("amount must be greater than zero")
    return value


def calculate_fee(amount) -> Decimal:
    """Return the fee for ``amount`` as a Decimal with exactly two decimal places."""
    value = to_decimal(amount)
    fee = max(value * FEE_RATE, MIN_FEE)
    return fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_total(amount) -> tuple[Decimal, Decimal]:
    """Return ``(fee, total)`` where total = amount + fee, both in exact cents."""
    value = to_decimal(amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    fee = calculate_fee(value)
    return fee, value + fee
