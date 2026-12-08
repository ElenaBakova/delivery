from typing import Protocol

from libs.errs import Error, Result

from .complete_order_command import CompleteOrderCommand


class CompleteOrderCommandHandler(Protocol):
    def handle(self, command: CompleteOrderCommand) -> Result[None, Error]: ...
