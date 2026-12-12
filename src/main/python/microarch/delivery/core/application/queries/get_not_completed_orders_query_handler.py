from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class NotCompletedOrder:
    id: UUID
    x: int
    y: int


class GetNotCompletedOrdersQueryHandler(Protocol):
    async def handle(self) -> list[NotCompletedOrder]: ...
