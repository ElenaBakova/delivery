import uuid

from microarch.delivery.contracts.basket_events_pb2 import (
    BasketConfirmedIntegrationEvent,
)
from microarch.delivery.core.application.commands.create_order_command import (
    CreateOrderCommand,
)
from microarch.delivery.core.application.commands.create_order_command_handler import (
    CreateOrderCommandHandler,
)


class BasketEventsConsumer:
    def __init__(self, handler: CreateOrderCommandHandler) -> None:
        self._handler = handler

    async def listen(self, message: bytes):
        event = BasketConfirmedIntegrationEvent(message.decode("utf-8"))
        address = event.address
        # Исключения из CreateOrderCommand и обработчика пробросятся дальше
        command = CreateOrderCommand(uuid.uuid4(), address.country, address.city, address.street, address.house, address.apartment, event.volume)

        return await self._handler.handle(command)


