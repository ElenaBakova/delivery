from typing import Protocol

from libs.errs import Error, Result

from .create_courier_command import CreateCourierCommand


class CreateCourierCommandHandler(Protocol):
    def handle(self, command: CreateCourierCommand) -> Result[None, Error]: ...
