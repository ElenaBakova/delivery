from dataclasses import dataclass
from typing import final
from uuid import UUID

from libs.errs.validate_required import validate_required
from microarch.delivery.core.domain.model.location.location import Location


@final
@dataclass(frozen=True)
class MoveCourierCommand:
    courier_id: UUID
    new_location: Location

    def __post_init__(self) -> None:
        validate_required(self.courier_id, UUID, "courier_id")
        validate_required(self.new_location, Location, "new_location")
