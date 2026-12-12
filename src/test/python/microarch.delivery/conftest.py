import os
from collections.abc import AsyncIterator
from uuid import uuid4

import pytest
from microarch.delivery.adapters.out.postgres.models import Base
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.schema import CreateSchema, DropSchema


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
async def postgres_sessions() -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    url = os.environ.get("DELIVERY_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set DELIVERY_TEST_DATABASE_URL")

    engine = create_async_engine(url, isolation_level="SERIALIZABLE")
    schema = f"delivery_test_{uuid4().hex}"
    try:
        async with engine.begin() as connection:
            await connection.execute(CreateSchema(schema))

        try:
            test_engine = engine.execution_options(schema_translate_map={None: schema})
            async with test_engine.begin() as connection:
                await connection.run_sync(Base.metadata.create_all)
            yield async_sessionmaker(test_engine, expire_on_commit=False)
        finally:
            async with engine.begin() as connection:
                await connection.execute(DropSchema(schema, cascade=True))
    finally:
        await engine.dispose()
