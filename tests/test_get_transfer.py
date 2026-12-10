import pytest


def test_returns_a_seeded_transfer(client):
    response = client.get("/transfers/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["customerId"] == 1
    assert (data["amount"], data["fee"], data["total"]) == ("100.00", "3.00", "103.00")
    assert data["status"] == "PAID"


def test_unknown_transfer_returns_404(client):
    response = client.get("/transfers/9999")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


@pytest.mark.parametrize("bad_id", ["abc", "0", "-3", "1.5", "99999999999999999999"])
def test_malformed_id_returns_400_not_a_server_error(client, bad_id):
    response = client.get(f"/transfers/{bad_id}")
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
