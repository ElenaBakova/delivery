from typing import Protocol

from libs.errs import Error, Result

from .move_courier_command import MoveCourierCommand


class MoveCourierCommandHandler(Protocol):
    async def handle(self, command: MoveCourierCommand) -> Result[None, Error]: ...
