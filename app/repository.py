"""All SQL lives here. Every query is parameterised (%s), never string-built."""
from decimal import Decimal

import psycopg

COLUMNS = "id, customer_id, recipient_id, amount, fee, total, status, created_at"
STATUSES = ("PENDING", "PAID", "FAILED", "CANCELLED")
