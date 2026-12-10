from typing import Protocol
from uuid import UUID

from microarch.delivery.core.domain.model.order.order import Order


class OrderRepository(Protocol):
    def add(self, order: Order) -> None:
        raise NotImplementedError

    async def update(self, order: Order) -> None:
        raise NotImplementedError

    async def get_by_id(self, order_id: UUID) -> Order | None:
        raise NotImplementedError

    async def get_one_created(self) -> Order | None:
        raise NotImplementedError

    async def get_all_assigned(self) -> list[Order]:
        raise NotImplementedError

    async def get_not_completed_orders(self) -> list[Order]:
        raise NotImplementedError

    async def commit(self) -> None:
        raise NotImplementedError
