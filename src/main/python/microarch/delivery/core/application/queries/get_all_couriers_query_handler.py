from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class CourierSummary:
    id: UUID
    name: str
    x: int
    y: int


class GetAllCouriersQueryHandler(Protocol):
    async def handle(self) -> list[CourierSummary]: ...
