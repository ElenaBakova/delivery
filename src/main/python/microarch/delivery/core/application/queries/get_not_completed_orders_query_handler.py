from typing import Protocol

from microarch.delivery.core.domain.model.order.order import Order


class GetNotCompletedOrdersQueryHandler(Protocol):
    def handle(self) -> list[Order]: ...
