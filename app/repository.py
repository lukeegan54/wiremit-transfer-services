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
