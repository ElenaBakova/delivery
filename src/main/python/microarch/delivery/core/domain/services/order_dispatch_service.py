from libs.errs import Error, Result
from microarch.delivery.core.domain.model.courier.courier import (
    Courier,
    CourierCapacityError,
)
from microarch.delivery.core.domain.model.order.order import Order
from microarch.delivery.core.domain.model.order.order_status import OrderStatus

_ORDER_NOT_CREATED = Error.of(
    "order.not.created", "Only a created order can be dispatched."
)


class OrderDispatchService:
    def dispatch(self, order: Order, couriers: list[Courier]) -> Result[Courier, Error]:
        if order.status is not OrderStatus.CREATED:
            return Result.failure(_ORDER_NOT_CREATED)

        available_couriers = sorted(
            (courier for courier in couriers if courier.can_take_new(order)),
            key=lambda courier: courier.count_distance_to_order(order),
        )
        if not available_couriers:
            return Result.failure(
                Error.of("courier.unavailable", "No courier has capacity for the order.")
            )

        return self.__assign(order, available_couriers[0])

    def __assign(self, order: Order, courier: Courier) -> Result[Courier, Error]:
        if order.status is not OrderStatus.CREATED:
            return Result.failure(_ORDER_NOT_CREATED)

        try:
            courier.assign_order(order)
        except CourierCapacityError:
            return Result.failure(
                Error.of(
                    "courier.capacity.exceeded",
                    "The selected courier has no capacity for the order.",
                )
            )

        order.change_order_status(OrderStatus.ASSIGNED)
        return Result.success(courier)
