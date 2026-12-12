from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from microarch.delivery.core.ports.unit_of_work import UnitOfWork

from .courier_repository_impl import CourierRepositoryImpl
from .order_repository_impl import OrderRepositoryImpl


class SqlAlchemyUnitOfWork:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self.orders = OrderRepositoryImpl(session)
        self.couriers = CourierRepositoryImpl(session)

    async def commit(self) -> None:
        await self._session.commit()


@asynccontextmanager
async def open_unit_of_work(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[UnitOfWork]:
    async with session_factory() as session:
        yield SqlAlchemyUnitOfWork(session)
