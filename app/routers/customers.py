from typing import Annotated

import psycopg
from fastapi import APIRouter, Depends, Path, Query

from app import repository as repo
from app.deps import get_conn
from app.errors import NotFound, ValidationFailed
from app.schemas import transfer_to_json
from app.validation import MAX_ID

router = APIRouter(tags=["customers"])

CustomerId = Annotated[int, Path(gt=0, le=MAX_ID)]
Conn = Annotated[psycopg.Connection, Depends(get_conn)]


@router.get("/customers/{customer_id}/transfers")
def list_customer_transfers(
    customer_id: CustomerId,
    conn: Conn,
    status: Annotated[str | None, Query(description="PENDING, PAID, FAILED or CANCELLED")] = None,
):
    """A customer's transfers, newest first. 404 if the customer does not exist."""
    wanted = None
    if status is not None:
        wanted = status.strip().upper()
        if wanted not in repo.STATUSES:
            allowed = ", ".join(repo.STATUSES)
            raise ValidationFailed(
                f"Invalid request: status must be one of {allowed}",
                [{"field": "status", "message": f"must be one of {allowed}"}],
            )

    if not repo.customer_exists(conn, customer_id):
        raise NotFound(f"Customer {customer_id} not found")
    return [transfer_to_json(r) for r in repo.list_customer_transfers(conn, customer_id, wanted)]
