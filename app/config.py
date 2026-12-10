"""Application settings, read from environment variables (12-factor style)."""
import os
from collections.abc import Mapping
from dataclasses import dataclass

from psycopg.conninfo import make_conninfo


@dataclass(frozen=True)
class Settings:
    user: str = "transfers"
    password: str = ""
    dbname: str = "transfers"
    host: str = "localhost"
    port: int = 5432

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Settings":
        env = os.environ if env is None else env
        return cls(
            user=env.get("POSTGRES_USER", cls.user),
            password=env.get("POSTGRES_PASSWORD", cls.password),
            dbname=env.get("POSTGRES_DB", cls.dbname),
            host=env.get("POSTGRES_HOST", cls.host),
            port=int(env.get("POSTGRES_PORT", cls.port)),
        )

    @property
    def conninfo(self) -> str:
        """libpq connection string; make_conninfo handles quoting/escaping."""
        parts = {
            "host": self.host,
            "port": self.port,
            "dbname": self.dbname,
            "user": self.user,
            "connect_timeout": 3,
        }
        if self.password:
            parts["password"] = self.password
        return make_conninfo(**parts)
