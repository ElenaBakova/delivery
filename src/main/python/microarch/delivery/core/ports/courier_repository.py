from typing import Protocol
from uuid import UUID

from microarch.delivery.core.domain.model.courier.courier import Courier


class CourierRepository(Protocol):
    def add(self, courier: Courier) -> None:
        raise NotImplementedError

    async def update(self, courier: Courier) -> None:
        raise NotImplementedError

    async def get_by_id(self, courier_id: UUID) -> Courier | None:
        raise NotImplementedError

    async def get_all(self) -> list[Courier]:
        raise NotImplementedError

    async def commit(self) -> None:
        raise NotImplementedError
