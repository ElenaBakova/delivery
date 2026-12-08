import os
from collections.abc import Iterator
from uuid import uuid4

import pytest
from microarch.delivery.adapters.out.postgres.models import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.schema import CreateSchema, DropSchema


@pytest.fixture
def postgres_sessions() -> Iterator[sessionmaker[Session]]:
    url = os.environ.get("DELIVERY_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set DELIVERY_TEST_DATABASE_URL")

    engine = create_engine(url)
    schema = f"delivery_test_{uuid4().hex}"
    try:
        with engine.begin() as connection:
            connection.execute(CreateSchema(schema))

        try:
            test_engine = engine.execution_options(schema_translate_map={None: schema})
            Base.metadata.create_all(test_engine)
            yield sessionmaker(test_engine)
        finally:
            with engine.begin() as connection:
                connection.execute(DropSchema(schema, cascade=True))
    finally:
        engine.dispose()
