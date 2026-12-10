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
