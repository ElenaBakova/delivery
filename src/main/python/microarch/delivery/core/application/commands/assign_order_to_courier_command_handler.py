from typing import Protocol

from libs.errs import Error, Result


class AssignOrderToCourierCommandHandler(Protocol):
    async def handle(self) -> Result[None, Error]: ...
