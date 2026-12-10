from typing import Protocol

from libs.errs import Error, Result

from .create_order_command import CreateOrderCommand


class CreateOrderCommandHandler(Protocol):
    def handle(self, command: CreateOrderCommand) -> Result[None, Error]: ...
