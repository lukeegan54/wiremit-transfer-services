"""POST /transfers. Seed facts: customer 1 owns recipients 1-2, customer 2 owns 3,
customer 3 owns 4-5, customer 4 has none. Seed already holds transfers 1-12."""
import pytest


def post(client, **overrides):
    body = {"customerId": 1, "recipientId": 1, "amount": 100}
    body.update(overrides)
    return client.post("/transfers", json=body)


def test_creates_pending_transfer_with_fee_and_total(client):
    response = post(client)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 13
    assert data["customerId"] == 1
    assert data["recipientId"] == 1
    assert data["amount"] == "100.00"
    assert data["fee"] == "3.00"
    assert data["total"] == "103.00"
    assert data["status"] == "PENDING"
    assert data["createdAt"]


def test_created_transfer_can_be_read_back(client):
    created = post(client, amount=250).json()
    fetched = client.get(f"/transfers/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json() == created


@pytest.mark.parametrize(
    ("amount", "fee", "total"),
    [(10, "2.00", "12.00"), (50, "2.00", "52.00"), (66.67, "2.00", "68.67"), (1000, "30.00", "1030.00")],
)
def test_fee_rule_is_applied(client, amount, fee, total):
    data = post(client, amount=amount).json()
    assert (data["fee"], data["total"]) == (fee, total)


def test_amount_may_be_sent_as_a_string(client):
    assert post(client, amount="75.50").status_code == 201


@pytest.mark.parametrize("amount", [9.99, 1000.01, 0, -20, 10.005, "abc", None, True])
def test_invalid_amount_returns_400_with_clear_message(client, amount):
    response = post(client, amount=amount)
    assert response.status_code == 400
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert error["message"].startswith("Invalid request: amount ")
    assert error["details"][0]["field"] == "amount"


def test_out_of_range_message_states_the_limits(client):
    message = post(client, amount=5).json()["error"]["message"]
    assert "between 10 and 1000" in message


def test_rejected_requests_save_nothing(client):
    post(client, amount=5)
    post(client, customerId=999)
    assert client.get("/transfers/13").status_code == 404
