"""FastAPI dependencies shared by the routers."""
from collections.abc import Iterator

import psycopg
from fastapi import Request


def get_conn(request: Request) -> Iterator[psycopg.Connection]:
    """One pooled connection per request.

    Leaving the ``with`` block commits; an exception rolls back. FastAPI runs the
    exit code before the response is sent, so a 201 always means the row is saved.
    """
    with request.app.state.pool.connection() as conn:
        yield conn
