from typing import Protocol

from microarch.delivery.core.domain.model.courier.courier import Courier


class GetAllCouriersQueryHandler(Protocol):
    def handle(self) -> list[Courier]: ...
