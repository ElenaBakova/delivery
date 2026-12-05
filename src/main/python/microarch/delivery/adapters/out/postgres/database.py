import os
from collections.abc import Mapping

from sqlalchemy import URL, Engine, create_engine

from .models import Base


def create_postgres_engine(config: Mapping[str, str | int]) -> Engine:
    url = URL.create(
        "postgresql+psycopg",
        username=str(config["username"]),
        password=os.getenv("DB_PASSWORD", str(config["password"])),
        host=str(config["host"]),
        port=int(config["port"]),
        database=str(config["name"]),
        query={"sslmode": str(config["sslmode"])},
    )
    return create_engine(url, isolation_level="SERIALIZABLE")


if __name__ == "__main__":
    from microarch.delivery.application_properties import load_configuration

    engine = create_postgres_engine(load_configuration()["database"])
    try:
        Base.metadata.create_all(engine)
    finally:
        engine.dispose()
