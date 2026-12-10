from libs.errs import Error, Result
from microarch.delivery.core.domain.model.location.location import Location
from microarch.delivery.core.domain.model.order.order import Order
from microarch.delivery.core.domain.model.volume.volume import Volume
from microarch.delivery.core.ports.order_repository import OrderRepository

from .create_order_command import CreateOrderCommand
from .create_order_command_handler import CreateOrderCommandHandler


class CreateOrderCommandHandlerImpl(CreateOrderCommandHandler):
    def __init__(self, orders: OrderRepository) -> None:
        self._orders = orders

    async def handle(self, command: CreateOrderCommand) -> Result[None, Error]:
        order = Order(command.order_id, Location.random(), Volume(command.volume))
        if await self._orders.get_by_id(command.order_id) is not None:
            return Result.failure(
                Error.of(
                    "order.already.exists",
                    f"Order {command.order_id} already exists.",
                )
            )

        self._orders.add(order)
        await self._orders.commit()
        return Result.success()
