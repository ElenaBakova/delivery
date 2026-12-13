from libs.errs import Error, Result
from microarch.delivery.core.domain.model.order.order import Order
from microarch.delivery.core.domain.model.volume.volume import Volume
from microarch.delivery.core.ports.geo_client import GeoClient
from microarch.delivery.core.ports.order_repository import OrderRepository

from .create_order_command import CreateOrderCommand
from .create_order_command_handler import CreateOrderCommandHandler


class CreateOrderCommandHandlerImpl(CreateOrderCommandHandler):
    def __init__(self, orders: OrderRepository, geo_client: GeoClient) -> None:
        self._orders = orders
        self._geo_client = geo_client

    async def handle(self, command: CreateOrderCommand) -> Result[None, Error]:
        if await self._orders.get_by_id(command.order_id) is not None:
            return Result.failure(
                Error.of(
                    "order.already.exists",
                    f"Order {command.order_id} already exists.",
                )
            )

        # get Location from Geo -> Success(Location(x=,y=))
        location = await self._geo_client.get_location(command.street)
        if location.is_failure:
            return Result.failure(location.error)

        self._orders.add(Order(command.order_id, location.value, Volume(command.volume)))
        await self._orders.commit()
        return Result.success()
