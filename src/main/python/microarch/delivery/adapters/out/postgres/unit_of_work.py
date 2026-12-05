from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.orm import Session, sessionmaker

from microarch.delivery.core.ports.unit_of_work import UnitOfWork

from .courier_repository_impl import CourierRepositoryImpl
from .order_repository_impl import OrderRepositoryImpl


class SqlAlchemyUnitOfWork:
    def __init__(self, session: Session) -> None:
        self._session = session
        self.orders = OrderRepositoryImpl(session)
        self.couriers = CourierRepositoryImpl(session)

    def commit(self) -> None:
        self._session.commit()


@contextmanager
def open_unit_of_work(session_factory: sessionmaker[Session]) -> Iterator[UnitOfWork]:
    with session_factory() as session:
        yield SqlAlchemyUnitOfWork(session)
