from microarch.delivery.core.ports.order_repository import OrderRepository

from .get_not_completed_orders_query_handler import (
    GetNotCompletedOrdersQueryHandler,
    NotCompletedOrder,
)


class GetNotCompletedOrdersQueryHandlerImpl(GetNotCompletedOrdersQueryHandler):
    def __init__(self, orders: OrderRepository) -> None:
        self._orders = orders

    async def handle(self) -> list[NotCompletedOrder]:
        orders = await self._orders.get_not_completed_orders()
        return [
            NotCompletedOrder(
                id=order.id,
                x=order.location.x,
                y=order.location.y,
            )
            for order in orders
        ]
