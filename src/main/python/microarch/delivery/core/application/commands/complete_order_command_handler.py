from typing import Protocol

from libs.errs import Error, Result

from .complete_order_command import CompleteOrderCommand


class CompleteOrderCommandHandler(Protocol):
    async def handle(self, command: CompleteOrderCommand) -> Result[None, Error]: ...
