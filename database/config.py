from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class DatabaseSettings:
    driver: str = "postgresql+psycopg"
    host: str = "localhost"
    port: int = 5432
    user: str = "postgres"
    password: str = "postgres"
    name: str = "postgres"
    echo: bool = False

    @property
    def url(self) -> str:
        return (
            f"{self.driver}://{self.user}:{self.password}@{self.host}:"
            f"{self.port}/{self.name}"
        )


def load_database_settings() -> DatabaseSettings:
    return DatabaseSettings(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        name=os.getenv("DB_NAME", "postgres"),
        echo=os.getenv("DB_ECHO", "false").lower() in {"1", "true", "yes"},
    )
