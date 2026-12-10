from collections.abc import Callable
from contextlib import AbstractAsyncContextManager
from typing import Protocol

from .courier_repository import CourierRepository
from .order_repository import OrderRepository


class UnitOfWork(Protocol):
    @property
    def orders(self) -> OrderRepository: ...

    @property
    def couriers(self) -> CourierRepository: ...

    async def commit(self) -> None: ...


OpenUnitOfWork = Callable[[], AbstractAsyncContextManager[UnitOfWork]]
