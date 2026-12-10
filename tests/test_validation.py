"""Unit tests for request validation (no database needed)."""
from decimal import Decimal

import pytest

from app.errors import ValidationFailed
from app.validation import CreateTransfer, validate_create_transfer


def fields_with_problems(body) -> set[str]:
    with pytest.raises(ValidationFailed) as info:
        validate_create_transfer(body)
    return {d["field"] for d in info.value.details}


def test_valid_body_is_parsed():
    result = validate_create_transfer({"customerId": 1, "recipientId": 2, "amount": 100})
    assert result == CreateTransfer(1, 2, Decimal("100.00"))


@pytest.mark.parametrize("amount", [10, 10.0, "10", "10.00", 1000, "1000.00", 66.67, "66.67"])
def test_amount_edges_and_formats_are_accepted(amount):
    assert validate_create_transfer({"customerId": 1, "recipientId": 1, "amount": amount})


@pytest.mark.parametrize("amount", [9.99, "9.99", 0, -50, 1000.01, "1000.01", 10.005, "abc", "", True, [], {}, "1e999", "NaN", "Infinity"])
def test_bad_amounts_are_rejected(amount):
    assert fields_with_problems({"customerId": 1, "recipientId": 1, "amount": amount}) == {"amount"}


@pytest.mark.parametrize("bad_id", [0, -1, 1.5, "abc", "", True, [], 2**63])
def test_bad_ids_are_rejected(bad_id):
    assert fields_with_problems({"customerId": bad_id, "recipientId": 1, "amount": 50}) == {"customerId"}
    assert fields_with_problems({"customerId": 1, "recipientId": bad_id, "amount": 50}) == {"recipientId"}


def test_missing_fields_are_all_reported_together():
    assert fields_with_problems({}) == {"customerId", "recipientId", "amount"}


def test_null_fields_count_as_missing():
    body = {"customerId": None, "recipientId": None, "amount": None}
    assert fields_with_problems(body) == {"customerId", "recipientId", "amount"}


@pytest.mark.parametrize("body", [None, [], "text", 5])
def test_body_must_be_an_object(body):
    with pytest.raises(ValidationFailed, match="JSON object"):
        validate_create_transfer(body)


def test_message_names_every_problem():
    with pytest.raises(ValidationFailed) as info:
        validate_create_transfer({"customerId": 1, "recipientId": 1, "amount": 5})
    assert "amount must be between 10 and 1000" in str(info.value)
