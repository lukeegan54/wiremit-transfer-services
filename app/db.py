"""PostgreSQL connection pool."""
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.config import Settings


def create_pool(settings: Settings) -> ConnectionPool:
    """Build (but do not open) a pool whose rows come back as dicts.

    The pool opens without waiting for the database, so the API can start before
    PostgreSQL is ready and /health reports the problem instead of a crash.
    """
    return ConnectionPool(
        conninfo=settings.conninfo,
        min_size=1,
        max_size=10,
        timeout=5,
        kwargs={"row_factory": dict_row},
        open=False,
    )
