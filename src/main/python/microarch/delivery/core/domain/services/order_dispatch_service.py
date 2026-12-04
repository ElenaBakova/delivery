from libs.errs import Error, Result
from microarch.delivery.core.domain.model.courier.courier import (
    Courier,
    CourierCapacityError,
)
from microarch.delivery.core.domain.model.order.order import Order
from microarch.delivery.core.domain.model.order.order_status import OrderStatus


class OrderDispatchService:
    def dispatch(self, order: Order, couriers: list[Courier]) -> Result[Courier, Error]:
        if order.status is not OrderStatus.CREATED:
            return Result.failure(
                Error.of("order.not.created", "Only a created order can be dispatched.")
            )

        available_couriers = sorted(
            (courier for courier in couriers if courier.can_take_new(order)),
            key=lambda courier: courier.count_distance_to_order(order),
        )
        if not available_couriers:
            return Result.failure(
                Error.of("courier.unavailable", "No courier has capacity for the order.")
            )

        assigned_courier = available_couriers[0]
        try:
            assigned_courier.assign_order(order)
        except CourierCapacityError:
            return Result.failure(
                Error.of(
                    "courier.capacity.exceeded",
                    "The selected courier has no capacity for the order.",
                )
            )

        order.change_order_status(OrderStatus.ASSIGNED)
        return Result.success(assigned_courier)
