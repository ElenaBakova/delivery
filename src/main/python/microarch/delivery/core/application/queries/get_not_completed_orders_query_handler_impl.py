from microarch.delivery.core.domain.model.order.order import Order
from microarch.delivery.core.ports.order_repository import OrderRepository

from .get_not_completed_orders_query_handler import GetNotCompletedOrdersQueryHandler


class GetNotCompletedOrdersQueryHandlerImpl(GetNotCompletedOrdersQueryHandler):
    def __init__(self, orders: OrderRepository) -> None:
        self._orders = orders

    def handle(self) -> list[Order]:
        return self._orders.get_not_completed_orders()
