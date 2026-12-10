"""Seed: customer 1 has transfers 1-5, customer 2 has 6-8, customer 3 has 9-12, customer 4 none."""
import pytest


def ids(response):
    return [t["id"] for t in response.json()]


def test_lists_only_that_customers_transfers(client):
    response = client.get("/customers/1/transfers")
    assert response.status_code == 200
    assert sorted(ids(response)) == [1, 2, 3, 4, 5]


def test_newest_first(client):
    created = [t["createdAt"] for t in client.get("/customers/3/transfers").json()]
    assert created == sorted(created, reverse=True)


def test_new_transfer_appears_first(client):
    new_id = client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": 20}).json()["id"]
    assert ids(client.get("/customers/1/transfers"))[0] == new_id


@pytest.mark.parametrize(
    ("status", "expected"),
    [("PAID", {1, 2, 3}), ("PENDING", {4}), ("CANCELLED", {5}), ("FAILED", set())],
)
def test_status_filter(client, status, expected):
    response = client.get("/customers/1/transfers", params={"status": status})
    assert response.status_code == 200
    assert set(ids(response)) == expected


def test_status_filter_ignores_case(client):
    assert ids(client.get("/customers/1/transfers", params={"status": "pending"})) == [4]


def test_invalid_status_returns_400(client):
    response = client.get("/customers/1/transfers", params={"status": "SENT"})
    assert response.status_code == 400
    assert "status must be one of" in response.json()["error"]["message"]


def test_customer_with_no_transfers_gets_an_empty_list(client):
    response = client.get("/customers/4/transfers")
    assert response.status_code == 200
    assert response.json() == []


def test_unknown_customer_returns_404(client):
    assert client.get("/customers/999/transfers").status_code == 404


def test_malformed_customer_id_returns_400(client):
    assert client.get("/customers/abc/transfers").status_code == 400
