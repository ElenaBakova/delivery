from dataclasses import dataclass
from typing import final
from uuid import UUID

from libs.errs.validate_required import validate_required


@final
@dataclass(frozen=True)
class CompleteOrderCommand:
    order_id: UUID
    courier_id: UUID

    def __post_init__(self) -> None:
        validate_required(self.order_id, UUID, "order_id")
        validate_required(self.courier_id, UUID, "courier_id")
