from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from microarch.delivery.core.domain.model.location.location import Location


@dataclass(frozen=True)
class NotCompletedOrder:
    id: UUID
    location: Location


class GetNotCompletedOrdersQueryHandler(Protocol):
    def handle(self) -> list[NotCompletedOrder]: ...
