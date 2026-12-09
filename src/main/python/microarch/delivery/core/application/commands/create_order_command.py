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

        for name, value in (
            ("country", self.country),
            ("city", self.city),
            ("street", self.street),
            ("house", self.house),
            ("apartment", self.apartment),
        ):
            validate_required(value, str, name)
            if not value.strip():
                raise ValueError(f"{name} must not be empty")

        if type(self.volume) is not int:
            raise TypeError("volume must be an integer")
        if self.volume <= 0:
            raise ValueError("volume must be positive")
