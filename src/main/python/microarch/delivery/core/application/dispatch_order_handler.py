from libs.errs import Error, Result
from microarch.delivery.core.domain.services.order_dispatch_service import (
    OrderDispatchService,
)
from microarch.delivery.core.ports.unit_of_work import OpenUnitOfWork


class DispatchOrderHandler:
    def __init__(
        self,
        open_unit_of_work: OpenUnitOfWork,
        dispatch_service: OrderDispatchService,
    ) -> None:
        self._open_unit_of_work = open_unit_of_work
        self._dispatch_service = dispatch_service

    async def handle(self) -> Result[None, Error]:
        async with self._open_unit_of_work() as unit_of_work:
            order = await unit_of_work.orders.get_one_created()
            if order is None:
                return Result.success()

            couriers = await unit_of_work.couriers.get_all()
            result = self._dispatch_service.dispatch(order, couriers)
            if result.is_failure:
                return Result.failure(result.error)

            await unit_of_work.orders.update(order)
            await unit_of_work.couriers.update(result.value)
            await unit_of_work.commit()
            return Result.success()
