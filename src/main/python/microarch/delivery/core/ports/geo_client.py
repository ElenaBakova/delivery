from typing import Protocol

from libs.errs import Error, Result
from microarch.delivery.core.domain.model.location.location import Location


class GeoClient(Protocol):
    async def get_location(self, street: str) -> Result[Location, Error]: ...
