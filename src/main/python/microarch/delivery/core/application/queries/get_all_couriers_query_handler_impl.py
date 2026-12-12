from microarch.delivery.core.ports.courier_repository import CourierRepository

from .get_all_couriers_query_handler import (
    CourierSummary,
    GetAllCouriersQueryHandler,
)


class GetAllCouriersQueryHandlerImpl(GetAllCouriersQueryHandler):
    def __init__(self, couriers: CourierRepository) -> None:
        self._couriers = couriers

    async def handle(self) -> list[CourierSummary]:
        couriers = await self._couriers.get_all()
        return [
            CourierSummary(
                id=courier.id,
                name=courier.name,
                x=courier.location.x,
                y=courier.location.y,
            )
            for courier in couriers
        ]
