"""All SQL lives here. Every query is parameterised (%s), never string-built."""
from decimal import Decimal

import psycopg

COLUMNS = "id, customer_id, recipient_id, amount, fee, total, status, created_at"
STATUSES = ("PENDING", "PAID", "FAILED", "CANCELLED")


def customer_exists(conn: psycopg.Connection, customer_id: int) -> bool:
    row = conn.execute("SELECT 1 FROM customers WHERE id = %s", (customer_id,)).fetchone()
    return row is not None


def recipient_belongs_to_customer(conn: psycopg.Connection, recipient_id: int, customer_id: int) -> bool:
    row = conn.execute(
        "SELECT 1 FROM recipients WHERE id = %s AND customer_id = %s",
        (recipient_id, customer_id),
    ).fetchone()
    return row is not None


def insert_transfer(
    conn: psycopg.Connection,
    customer_id: int,
    recipient_id: int,
    amount: Decimal,
    fee: Decimal,
    total: Decimal,
) -> dict:
    """Insert a PENDING transfer and return the saved row."""
    return conn.execute(
        f"""
        INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)
        VALUES (%s, %s, %s, %s, %s, 'PENDING')
        RETURNING {COLUMNS}
        """,
        (customer_id, recipient_id, amount, fee, total),
    ).fetchone()


def get_transfer(conn: psycopg.Connection, transfer_id: int) -> dict | None:
    return conn.execute(
        f"SELECT {COLUMNS} FROM transfers WHERE id = %s", (transfer_id,)
    ).fetchone()


def cancel_pending_transfer(conn: psycopg.Connection, transfer_id: int) -> dict | None:
    """Atomically move PENDING -> CANCELLED.

    The status test and the change happen in one UPDATE, so two simultaneous
    cancels (or a cancel racing a payment) cannot both win. Returns None when
    the transfer is missing or no longer PENDING; the caller tells those apart.
    """
    return conn.execute(
        f"""
        UPDATE transfers SET status = 'CANCELLED'
        WHERE id = %s AND status = 'PENDING'
        RETURNING {COLUMNS}
        """,
        (transfer_id,),
    ).fetchone()


def list_customer_transfers(conn: psycopg.Connection, customer_id: int, status: str | None = None) -> list[dict]:
    """Newest first; id breaks ties so the order is stable. Optional status filter."""
    sql = f"SELECT {COLUMNS} FROM transfers WHERE customer_id = %s"
    params: list = [customer_id]
    if status is not None:
        sql += " AND status = %s"
        params.append(status)
    sql += " ORDER BY created_at DESC, id DESC"
    return conn.execute(sql, params).fetchall()
