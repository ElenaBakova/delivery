from dataclasses import dataclass
from typing import final
from uuid import UUID

from libs.errs.validate_required import validate_required


@final
@dataclass(frozen=True)
class CreateOrderCommand:
    order_id: UUID
    country: str
    city: str
    street: str
    house: str
    apartment: str
    volume: int

    def __post_init__(self) -> None:
        validate_required(self.order_id, UUID, "order_id")
