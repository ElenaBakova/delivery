from uuid import uuid4

import pytest
from microarch.delivery.core.domain.model.courier.courier import Courier
from microarch.delivery.core.domain.model.location.location import Location
from microarch.delivery.core.domain.model.order.order import Order
from microarch.delivery.core.domain.model.order.order_status import OrderStatus
from microarch.delivery.core.domain.model.volume.volume import Volume
from microarch.delivery.core.domain.services.order_dispatch_service import (
    OrderDispatchService,
)


def test_dispatch_assigns_only_the_nearest_courier():
    location = Location(5, 5)
    order = Order(uuid4(), location, Volume(20))
    farther = Courier("Farther", Location(7, 7))
    nearest = Courier("Nearest", Location(5, 6))
    couriers = [farther, nearest]

    result = OrderDispatchService().dispatch(order, couriers)

    assert result.is_success
    assert result.value is nearest
    assert order.status is OrderStatus.ASSIGNED
    assert farther.can_take_new(order)
    assert not nearest.can_take_new(order)


def test_dispatch_ranks_by_manhattan_distance_from_current_locations():
    order = Order(uuid4(), Location(5, 5), Volume(1))
    diagonal = Courier("Diagonal", Location(7, 7))
    moved = Courier("Moved", Location(9, 5))
    moved.move(Location(8, 5))

    result = OrderDispatchService().dispatch(order, [diagonal, moved])

    assert result.value is moved


def test_dispatch_chooses_first_courier_at_equal_distance():
    order = Order(uuid4(), Location(5, 5), Volume(1))
    first = Courier("First", Location(5, 4))
    second = Courier("Second", Location(4, 5))

    result = OrderDispatchService().dispatch(order, [first, second])

    assert result.value is first


def test_dispatch_skips_closer_courier_with_insufficient_remaining_capacity():
    location = Location(5, 5)
    order = Order(uuid4(), location, Volume(10))
    closer = Courier("Closer", location)
    closer.assign_order(Order(uuid4(), location, Volume(11)))
    farther = Courier("Farther", Location(6, 5))
    farther.assign_order(Order(uuid4(), location, Volume(10)))

    result = OrderDispatchService().dispatch(order, [closer, farther])

    assert result.value is farther
    assert order.status is OrderStatus.ASSIGNED
    next_order = Order(uuid4(), location, Volume(1))
    assert closer.can_take_new(next_order)
    assert not farther.can_take_new(next_order)


def test_dispatch_fails_when_no_couriers_are_provided():
    order = Order(uuid4(), Location(5, 5), Volume(1))

    result = OrderDispatchService().dispatch(order, [])

    assert result.is_failure
    assert result.error.code == "courier.unavailable"
    assert order.status is OrderStatus.CREATED


def test_dispatch_fails_when_all_couriers_are_full():
    location = Location(5, 5)
    order = Order(uuid4(), location, Volume(1))
    couriers = [Courier("First", location), Courier("Second", location)]
    for courier in couriers:
        courier.assign_order(Order(uuid4(), location, Volume(20)))

    result = OrderDispatchService().dispatch(order, couriers)

    assert result.is_failure
    assert result.error.code == "courier.unavailable"
    assert order.status is OrderStatus.CREATED


def test_dispatch_fails_if_selected_courier_cannot_take_the_order(
    monkeypatch: pytest.MonkeyPatch,
):
    location = Location(5, 5)
    order = Order(uuid4(), location, Volume(1))
    courier = Courier("Courier", location)
    courier.assign_order(Order(uuid4(), location, Volume(20)))
    # The courier appears available during selection, then rejects the assignment.
    capacity_checks = iter([True, False])
    monkeypatch.setattr(courier, "can_take_new", lambda order: next(capacity_checks))

    result = OrderDispatchService().dispatch(order, [courier])

    assert result.is_failure
    assert result.error.code == "courier.capacity.exceeded"
    assert order.status is OrderStatus.CREATED


@pytest.mark.parametrize("status", [OrderStatus.ASSIGNED, OrderStatus.COMPLETED])
def test_dispatch_rejects_orders_that_are_not_created(status: OrderStatus):
    location = Location(5, 5)
    order = Order(uuid4(), location, Volume(20))
    courier = Courier("Courier", location)
    order.change_order_status(OrderStatus.ASSIGNED)
    if status is OrderStatus.COMPLETED:
        order.change_order_status(OrderStatus.COMPLETED)

    result = OrderDispatchService().dispatch(order, [courier])

    assert result.is_failure
    assert result.error.code == "order.not.created"
    assert order.status is status
    assert courier.can_take_new(order)
