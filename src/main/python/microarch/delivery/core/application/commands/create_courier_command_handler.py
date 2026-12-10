from typing import Protocol
from uuid import UUID

from libs.errs import Error, Result

from .create_courier_command import CreateCourierCommand


class CreateCourierCommandHandler(Protocol):
    async def handle(self, command: CreateCourierCommand) -> Result[UUID, Error]: ...
