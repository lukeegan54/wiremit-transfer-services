"""Unit tests for the fee rule: 3% of the amount, minimum USD 2.00."""
from decimal import Decimal

import pytest

from app.fees import calculate_fee


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
    ],
)
def test_cases_from_the_brief(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


def test_fee_is_always_returned_with_two_decimal_places():
    # str() shows the exponent, so "2.00" proves cents precision, not just value.
    assert str(calculate_fee(Decimal("10"))) == "2.00"
    assert str(calculate_fee(Decimal("100"))) == "3.00"
    assert str(calculate_fee(Decimal("1000"))) == "30.00"


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        ("66.66", "2.00"),   # 1.9998 -> minimum fee applies
        ("66.67", "2.00"),   # 2.0001 -> rounds to 2.00 either way
        ("66.84", "2.01"),   # 2.0052 -> first amount whose 3% beats the minimum
        ("83.33", "2.50"),   # 2.4999 -> rounds down
        ("83.50", "2.51"),   # 2.505 exactly half a cent -> rounds UP (half-up)
        ("120.50", "3.62"),  # 3.615 exactly half a cent -> rounds UP
        ("200.00", "6.00"),
        ("999.99", "30.00"),  # 29.9997 -> rounds up to 30.00
    ],
)
def test_rounding_and_minimum_fee_boundary(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)
