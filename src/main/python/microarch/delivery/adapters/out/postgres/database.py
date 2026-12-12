import asyncio
import os
from collections.abc import Mapping

from sqlalchemy import URL
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from .models import Base


def create_postgres_engine(config: Mapping[str, str | int]) -> AsyncEngine:
    url = URL.create(
        "postgresql+psycopg",
        username=str(config["username"]),
        password=os.getenv("DB_PASSWORD", str(config["password"])),
        host=str(config["host"]),
        port=int(config["port"]),
        database=str(config["name"]),
        query={"sslmode": str(config["sslmode"])},
    )
    return create_async_engine(url, isolation_level="SERIALIZABLE")


async def _create_tables() -> None:
    from microarch.delivery.application_properties import load_configuration

    engine = create_postgres_engine(load_configuration()["database"])
    try:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(_create_tables())
