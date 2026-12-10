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


@pytest.mark.parametrize("amount", [100, "100", "100.00", 100.0, Decimal("100")])
def test_accepts_int_str_float_and_decimal(amount):
    assert calculate_fee(amount) == Decimal("3.00")


def test_float_input_does_not_leak_binary_rounding_error():
    # 0.1 + 0.2 style noise: 66.67 as a float is 66.6700000000000017...
    assert calculate_fee(66.67) == Decimal("2.00")
    assert calculate_fee(83.5) == Decimal("2.51")


@pytest.mark.parametrize(
    "bad",
    [0, -1, "-50.00", "0.00", float("nan"), float("inf"), "abc", "", None, True, [], {}],
)
def test_rejects_invalid_amounts(bad):
    with pytest.raises(ValueError):
        calculate_fee(bad)


def test_calculate_total_adds_fee_to_amount():
    from app.fees import calculate_total

    assert calculate_total("100.00") == (Decimal("3.00"), Decimal("103.00"))
    assert calculate_total("10") == (Decimal("2.00"), Decimal("12.00"))
    assert calculate_total("1000") == (Decimal("30.00"), Decimal("1030.00"))
