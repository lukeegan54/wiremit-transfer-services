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
from decimal import Decimal

FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")
