from libs.errs import Error, Result
from microarch.delivery.core.domain.services.order_dispatch_service import (
    OrderDispatchService,
)
from microarch.delivery.core.ports.unit_of_work import OpenUnitOfWork

from ..dispatch_order_handler import DispatchOrderHandler
from .assign_order_to_courier_command_handler import AssignOrderToCourierCommandHandler


class AssignOrderToCourierCommandHandlerImpl(AssignOrderToCourierCommandHandler):
    def __init__(
        self,
        open_unit_of_work: OpenUnitOfWork,
        dispatch_service: OrderDispatchService,
    ) -> None:
        self._dispatch_order = DispatchOrderHandler(open_unit_of_work, dispatch_service)

    async def handle(self) -> Result[None, Error]:
        return await self._dispatch_order.handle()
