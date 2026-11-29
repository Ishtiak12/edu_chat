"""Database connection management."""
import psycopg
from pgvector.psycopg import register_vector
from psycopg_pool import ConnectionPool

from config import DATABASE_URL

_pool: ConnectionPool | None = None


def get_connection():
    """Return a pooled connection with the pgvector type adapter registered."""
    global _pool
    if _pool is None:
        _pool = ConnectionPool(
            conninfo=DATABASE_URL,
            min_size=1,
            max_size=10,
            configure=register_vector,
            open=True,
        )
    return _pool.connection()
