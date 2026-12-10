"""Seed: transfer 4 is PENDING (customer 1), transfer 1 is PAID, 5 is CANCELLED, 7 is FAILED."""
import pytest


def test_cancels_a_pending_transfer(client):
    response = client.patch("/transfers/4/cancel")
    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"


def test_cancellation_is_persisted(client):
    client.patch("/transfers/4/cancel")
    assert client.get("/transfers/4").json()["status"] == "CANCELLED"


def test_cancelling_twice_returns_409(client):
    assert client.patch("/transfers/4/cancel").status_code == 200
    again = client.patch("/transfers/4/cancel")
    assert again.status_code == 409
    assert again.json()["error"]["code"] == "CONFLICT"
    assert "CANCELLED" in again.json()["error"]["message"]


@pytest.mark.parametrize(("transfer_id", "status"), [(1, "PAID"), (5, "CANCELLED"), (7, "FAILED")])
def test_non_pending_transfers_return_409_and_are_unchanged(client, transfer_id, status):
    response = client.patch(f"/transfers/{transfer_id}/cancel")
    assert response.status_code == 409
    assert status in response.json()["error"]["message"]
    assert client.get(f"/transfers/{transfer_id}").json()["status"] == status


def test_unknown_transfer_returns_404(client):
    assert client.patch("/transfers/9999/cancel").status_code == 404


def test_malformed_id_returns_400(client):
    assert client.patch("/transfers/abc/cancel").status_code == 400


def test_a_new_transfer_can_be_created_then_cancelled(client):
    new_id = client.post("/transfers", json={"customerId": 2, "recipientId": 3, "amount": 40}).json()["id"]
    assert client.patch(f"/transfers/{new_id}/cancel").json()["status"] == "CANCELLED"
