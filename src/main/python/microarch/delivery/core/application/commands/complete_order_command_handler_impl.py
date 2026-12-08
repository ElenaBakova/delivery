from libs.errs import Error, GeneralErrors, Result
from microarch.delivery.core.domain.model.order.order_status import OrderStatus
from microarch.delivery.core.ports.unit_of_work import OpenUnitOfWork

from .complete_order_command import CompleteOrderCommand
from .complete_order_command_handler import CompleteOrderCommandHandler


class CompleteOrderCommandHandlerImpl(CompleteOrderCommandHandler):
    def __init__(self, open_unit_of_work: OpenUnitOfWork) -> None:
        self._open_unit_of_work = open_unit_of_work

    def handle(self, command: CompleteOrderCommand) -> Result[None, Error]:
        with self._open_unit_of_work() as unit_of_work:
            order = unit_of_work.orders.get_by_id(command.order_id)
            if order is None:
                return Result.failure(
                    GeneralErrors.not_found("Order", command.order_id)
                )
            if order.status is not OrderStatus.ASSIGNED:
                return Result.failure(
                    Error.of(
                        "order.not.assigned", "Only an assigned order can be completed."
                    )
                )

            courier = unit_of_work.couriers.get_by_id(command.courier_id)
            if courier is None:
                return Result.failure(
                    GeneralErrors.not_found(
                        "Courier assigned to order", command.order_id
                    )
                )

            try:
                courier.complete_assignment(command.order_id)
            except ValueError as error:
                return Result.failure(Error.of("order.cannot.complete", str(error)))

            order.change_order_status(OrderStatus.COMPLETED)
            unit_of_work.orders.update(order)
            unit_of_work.couriers.update(courier)
            unit_of_work.commit()
            return Result.success()
