from collections.abc import Callable
from contextlib import AbstractContextManager

from libs.errs import Error, Result
from microarch.delivery.core.domain.services.order_dispatch_service import (
    OrderDispatchService,
)
from microarch.delivery.core.ports.unit_of_work import UnitOfWork


class DispatchOrderHandler:
    def __init__(
        self,
        open_unit_of_work: Callable[[], AbstractContextManager[UnitOfWork]],
        dispatch_service: OrderDispatchService,
    ) -> None:
        self._open_unit_of_work = open_unit_of_work
        self._dispatch_service = dispatch_service

    def handle(self) -> Result[None, Error]:
        with self._open_unit_of_work() as unit_of_work:
            order = unit_of_work.orders.get_one_created()
            if order is None:
                return Result.success()

            result = self._dispatch_service.dispatch(order, unit_of_work.couriers.get_all())
            if result.is_failure:
                return Result.failure(result.error)

            unit_of_work.orders.update(order)
            unit_of_work.couriers.update(result.value)
            unit_of_work.commit()
            return Result.success()
