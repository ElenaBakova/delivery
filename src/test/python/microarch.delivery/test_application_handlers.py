from functools import partial
from uuid import uuid4

import pytest
from microarch.delivery.adapters.out.postgres.courier_repository_impl import (
    CourierRepositoryImpl,
)
from microarch.delivery.adapters.out.postgres.order_repository_impl import (
    OrderRepositoryImpl,
)
from microarch.delivery.adapters.out.postgres.unit_of_work import open_unit_of_work
from microarch.delivery.core.application.commands.assign_order_to_courier_command_handler_impl import (
    AssignOrderToCourierCommandHandlerImpl,
)
from microarch.delivery.core.application.commands.complete_order_command import (
    CompleteOrderCommand,
)
from microarch.delivery.core.application.commands.complete_order_command_handler_impl import (
    CompleteOrderCommandHandlerImpl,
)
from microarch.delivery.core.application.commands.create_courier_command import (
    CreateCourierCommand,
)
from microarch.delivery.core.application.commands.create_courier_command_handler_impl import (
    CreateCourierCommandHandlerImpl,
)
from microarch.delivery.core.application.commands.create_order_command import (
    CreateOrderCommand,
)
from microarch.delivery.core.application.commands.create_order_command_handler_impl import (
    CreateOrderCommandHandlerImpl,
)
from microarch.delivery.core.application.commands.move_courier_command import (
    MoveCourierCommand,
)
from microarch.delivery.core.application.commands.move_courier_command_handler_impl import (
    MoveCourierCommandHandlerImpl,
)
from microarch.delivery.core.application.queries.get_all_couriers_query_handler_impl import (
    GetAllCouriersQueryHandlerImpl,
)
from microarch.delivery.core.application.queries.get_not_completed_orders_query_handler import (
    NotCompletedOrder,
)
from microarch.delivery.core.application.queries.get_not_completed_orders_query_handler_impl import (
    GetNotCompletedOrdersQueryHandlerImpl,
)
from microarch.delivery.core.domain.model.courier.courier import Courier
from microarch.delivery.core.domain.model.location.location import Location
from microarch.delivery.core.domain.model.order.order import Order
from microarch.delivery.core.domain.model.order.order_status import OrderStatus
from microarch.delivery.core.domain.model.volume.volume import Volume
from microarch.delivery.core.domain.services.order_dispatch_service import (
    OrderDispatchService,
)
from sqlalchemy.orm import Session, sessionmaker


def test_create_order_commits_and_rejects_duplicate(
    postgres_sessions: sessionmaker[Session],
):
    command = CreateOrderCommand(
        order_id=uuid4(),
        country="Country",
        city="City",
        street="Street",
        house="1",
        apartment="2",
        volume=5,
    )

    with postgres_sessions() as session:
        handler = CreateOrderCommandHandlerImpl(OrderRepositoryImpl(session))
        assert handler.handle(command).is_success

    with postgres_sessions() as session:
        orders = OrderRepositoryImpl(session)
        order = orders.get_by_id(command.order_id)
        assert order is not None
        assert order.status is OrderStatus.CREATED
        assert order.volume == Volume(5)
        duplicate = CreateOrderCommandHandlerImpl(orders).handle(command)
        assert duplicate.is_failure
        assert duplicate.error.code == "order.already.exists"


def test_created_couriers_are_returned_by_query(postgres_sessions: sessionmaker[Session]):
    with postgres_sessions() as session:
        handler = CreateCourierCommandHandlerImpl(CourierRepositoryImpl(session))
        assert handler.handle(CreateCourierCommand(name="First")).is_success
        assert handler.handle(CreateCourierCommand(name="Second")).is_success

    with postgres_sessions() as session:
        couriers = GetAllCouriersQueryHandlerImpl(
            CourierRepositoryImpl(session)
        ).handle()
        assert sorted(courier.name for courier in couriers) == ["First", "Second"]


@pytest.mark.parametrize(
    "destination, can_move",
    [(Location(2, 1), True), (Location(3, 1), False)],
)
def test_move_courier_persists_only_valid_moves(
    postgres_sessions: sessionmaker[Session], destination: Location, can_move: bool
):
    start = Location(1, 1)
    courier = Courier("Courier", start)
    with postgres_sessions() as session:
        couriers = CourierRepositoryImpl(session)
        couriers.add(courier)
        couriers.commit()

        handler = MoveCourierCommandHandlerImpl(couriers)
        result = handler.handle(MoveCourierCommand(courier.id, destination))
        assert result.is_success is can_move
        if not can_move:
            assert result.error.code == "courier.cannot.move"

    with postgres_sessions() as session:
        saved_courier = CourierRepositoryImpl(session).get_by_id(courier.id)
        assert saved_courier is not None
        assert saved_courier.location == (destination if can_move else start)


def test_dispatch_and_complete_order_update_the_not_completed_orders_query(
    postgres_sessions: sessionmaker[Session],
):
    open_uow = partial(open_unit_of_work, postgres_sessions)
    location = Location(2, 2)
    nearest = Courier("Nearest", location)
    first = Order(uuid4(), location, Volume(5))
    second = Order(uuid4(), Location(2, 3), Volume(5))
    expected = [
        NotCompletedOrder(id=first.id, location=first.location),
        NotCompletedOrder(id=second.id, location=second.location),
    ]
    with open_uow() as uow:
        uow.couriers.add(Courier("Farther", Location(8, 8)))
        uow.couriers.add(nearest)
        uow.orders.add(first)
        uow.orders.add(second)
        uow.commit()

    dispatch = AssignOrderToCourierCommandHandlerImpl(open_uow, OrderDispatchService())
    assert dispatch.handle().is_success

    with postgres_sessions() as session:
        query = GetNotCompletedOrdersQueryHandlerImpl(OrderRepositoryImpl(session))
        assert set(query.handle()) == set(expected)

        courier = CourierRepositoryImpl(session).get_by_id(nearest.id)
        assert courier is not None
        assignment, = courier.assignments
        assigned_id = assignment.order_id

    complete = CompleteOrderCommandHandlerImpl(open_uow)
    assert complete.handle(CompleteOrderCommand(assigned_id, nearest.id)).is_success

    with postgres_sessions() as session:
        orders = OrderRepositoryImpl(session)
        remaining = GetNotCompletedOrdersQueryHandlerImpl(orders).handle()
        assert remaining == [order for order in expected if order.id != assigned_id]
        completed = orders.get_by_id(assigned_id)
        assert completed is not None and completed.status is OrderStatus.COMPLETED
        courier = CourierRepositoryImpl(session).get_by_id(nearest.id)
        assert courier is not None
        assert not courier.assignments
