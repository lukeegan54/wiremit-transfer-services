"""Shape of transfers in API responses.

Money is returned as strings ("52.00"), not JSON numbers, so no client can lose
cents to floating-point rounding. Requests accept numbers or numeric strings.
"""


def transfer_to_json(row: dict) -> dict:
    return {
        "id": row["id"],
        "customerId": row["customer_id"],
        "recipientId": row["recipient_id"],
        "amount": str(row["amount"]),
        "fee": str(row["fee"]),
        "total": str(row["total"]),
        "status": row["status"],
        "createdAt": row["created_at"].isoformat(),
    }
