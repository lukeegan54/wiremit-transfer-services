from typing import Annotated, Any

import psycopg
from fastapi import APIRouter, Body, Depends, Path

from app import repository as repo
from app.deps import get_conn
from app.errors import Conflict, NotFound, ValidationFailed
from app.fees import calculate_total
from app.schemas import transfer_to_json
from app.validation import MAX_ID, validate_create_transfer

router = APIRouter(tags=["transfers"])

TransferId = Annotated[int, Path(gt=0, le=MAX_ID)]
Conn = Annotated[psycopg.Connection, Depends(get_conn)]


@router.post("/transfers", status_code=201)
def create_transfer(body: Annotated[dict[str, Any], Body()], conn: Conn):
    """Validate, price and save a PENDING transfer."""
    data = validate_create_transfer(body)

    if not repo.customer_exists(conn, data.customer_id):
        raise ValidationFailed(
            "Invalid request: customerId does not match any customer",
            [{"field": "customerId", "message": "does not match any customer"}],
        )
    # One message for "no such recipient" and "someone else's recipient" so the
    # API does not reveal which recipient ids exist for other customers.
    if not repo.recipient_belongs_to_customer(conn, data.recipient_id, data.customer_id):
        raise ValidationFailed(
            "Invalid request: recipientId is not a recipient of this customer",
            [{"field": "recipientId", "message": "is not a recipient of this customer"}],
        )

    fee, total = calculate_total(data.amount)
    row = repo.insert_transfer(conn, data.customer_id, data.recipient_id, data.amount, fee, total)
    return transfer_to_json(row)


@router.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: TransferId, conn: Conn):
    row = repo.get_transfer(conn, transfer_id)
    if row is None:
        raise NotFound(f"Transfer {transfer_id} not found")
    return transfer_to_json(row)


@router.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: TransferId, conn: Conn):
    """Cancel a PENDING transfer; 404 if unknown, 409 if it is no longer PENDING."""
    row = repo.cancel_pending_transfer(conn, transfer_id)
    if row is not None:
        return transfer_to_json(row)

    existing = repo.get_transfer(conn, transfer_id)
    if existing is None:
        raise NotFound(f"Transfer {transfer_id} not found")
    raise Conflict(
        f"Only PENDING transfers can be cancelled; transfer {transfer_id} is {existing['status']}"
    )
