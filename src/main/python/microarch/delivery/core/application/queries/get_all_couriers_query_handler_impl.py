from microarch.delivery.core.domain.model.courier.courier import Courier
from microarch.delivery.core.ports.courier_repository import CourierRepository

from .get_all_couriers_query_handler import GetAllCouriersQueryHandler


class GetAllCouriersQueryHandlerImpl(GetAllCouriersQueryHandler):
    def __init__(self, couriers: CourierRepository) -> None:
        self._couriers = couriers

    def handle(self) -> list[Courier]:
        return self._couriers.get_all()
