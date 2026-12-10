from contextlib import nullcontext
from unittest.mock import Mock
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
from microarch.delivery.core.application.commands.create_courier_command import (
    CreateCourierCommand,
)
from microarch.delivery.core.application.commands.create_order_command import (
    CreateOrderCommand,
)
from microarch.delivery.core.application.commands.move_courier_command import (
    MoveCourierCommand,
)
from microarch.delivery.core.application.queries.get_all_couriers_query_handler import (
    CourierSummary,
)
from microarch.delivery.core.application.queries.get_not_completed_orders_query_handler import (
    NotCompletedOrder,
)
from microarch.delivery.core.domain.model.courier.courier import Courier
from microarch.delivery.core.domain.model.location.location import Location
from microarch.delivery.core.domain.model.order.order import Order
from microarch.delivery.core.domain.model.order.order_status import OrderStatus
from microarch.delivery.core.domain.model.volume.volume import Volume
from microarch.delivery.core.domain.services.order_dispatch_service import (
    OrderDispatchService,
)
from microarch.delivery.core.ports.courier_repository import CourierRepository
from microarch.delivery.core.ports.order_repository import OrderRepository
from microarch.delivery.core.ports.unit_of_work import UnitOfWork
from microarch.delivery.handler_factory import HandlerFactory
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

pytestmark = pytest.mark.anyio


async def test_assign_order_updates_both_aggregates_and_commits_once() -> None:
    location = Location(2, 2)
    order = Order(uuid4(), location, Volume(5))
    courier = Courier("Courier", location)
    orders = Mock(spec=OrderRepository)
    orders.get_one_created.return_value = order
    couriers = Mock(spec=CourierRepository)
    couriers.get_all.return_value = [courier]
    unit_of_work = Mock(spec=UnitOfWork, orders=orders, couriers=couriers)
    handler = AssignOrderToCourierCommandHandlerImpl(
        lambda: nullcontext(unit_of_work), OrderDispatchService()
    )

    assert (await handler.handle()).is_success

    assert order.status is OrderStatus.ASSIGNED
    assert [assignment.order_id for assignment in courier.assignments] == [order.id]
    orders.update.assert_awaited_once_with(order)
    couriers.update.assert_awaited_once_with(courier)
    unit_of_work.commit.assert_awaited_once_with()


async def test_create_order_commits_and_rejects_duplicate(
    postgres_sessions: async_sessionmaker[AsyncSession],
) -> None:
    command = CreateOrderCommand(
        order_id=uuid4(),
        country="Country",
        city="City",
        street="Street",
        house="1",
        apartment="2",
        volume=5,
    )

    handler = HandlerFactory(postgres_sessions).create_order()
    assert (await handler.handle(command)).is_success

    async with postgres_sessions() as session:
        order = await OrderRepositoryImpl(session).get_by_id(command.order_id)
    assert order is not None
    assert order.status is OrderStatus.CREATED
    assert order.volume == Volume(5)
    duplicate = await handler.handle(command)
    assert duplicate.is_failure
    assert duplicate.error.code == "order.already.exists"


async def test_created_couriers_are_returned_by_query(
    postgres_sessions: async_sessionmaker[AsyncSession],
) -> None:
    handlers = HandlerFactory(postgres_sessions)
    handler = handlers.create_courier()
    first = await handler.handle(CreateCourierCommand(name="First"))
    second = await handler.handle(CreateCourierCommand(name="Second"))
    assert first.is_success
    assert second.is_success

    couriers = await handlers.get_all_couriers().handle()
    assert {courier.name: courier.id for courier in couriers} == {
        "First": first.value,
        "Second": second.value,
    }


@pytest.mark.parametrize(
    "destination, can_move",
    [(Location(2, 1), True), (Location(3, 1), False)],
)
async def test_move_courier_persists_only_valid_moves(
    postgres_sessions: async_sessionmaker[AsyncSession],
    destination: Location,
    can_move: bool,
) -> None:
    start = Location(1, 1)
    courier = Courier("Courier", start)
    async with postgres_sessions() as session:
        couriers = CourierRepositoryImpl(session)
        couriers.add(courier)
        await couriers.commit()

    handlers = HandlerFactory(postgres_sessions)
    result = await handlers.move_courier().handle(
        MoveCourierCommand(courier.id, destination)
    )
    assert result.is_success is can_move
    if not can_move:
        assert result.error.code == "courier.cannot.move"

    expected_location = destination if can_move else start
    assert await handlers.get_all_couriers().handle() == [
        CourierSummary(
            id=courier.id,
            name="Courier",
            x=expected_location.x,
            y=expected_location.y,
        )
    ]


async def test_dispatch_and_complete_order_update_the_not_completed_orders_query(
    postgres_sessions: async_sessionmaker[AsyncSession],
) -> None:
    handlers = HandlerFactory(postgres_sessions)
    location = Location(2, 2)
    nearest = Courier("Nearest", location)
    first = Order(uuid4(), location, Volume(5))
    second = Order(uuid4(), Location(2, 3), Volume(5))
    expected = [
        NotCompletedOrder(id=first.id, x=2, y=2),
        NotCompletedOrder(id=second.id, x=2, y=3),
    ]
    async with open_unit_of_work(postgres_sessions) as uow:
        uow.couriers.add(Courier("Farther", Location(8, 8)))
        uow.couriers.add(nearest)
        uow.orders.add(first)
        uow.orders.add(second)
        await uow.commit()

    assert (await handlers.assign_order_to_courier().handle()).is_success
    query = handlers.get_not_completed_orders()
    assert set(await query.handle()) == set(expected)

    async with postgres_sessions() as session:
        courier = await CourierRepositoryImpl(session).get_by_id(nearest.id)
        assert courier is not None
        (assignment,) = courier.assignments
        assigned_id = assignment.order_id

    complete = handlers.complete_order()
    assert (await complete.handle(CompleteOrderCommand(assigned_id, nearest.id))).is_success

    assert await query.handle() == [order for order in expected if order.id != assigned_id]
    async with postgres_sessions() as session:
        completed = await OrderRepositoryImpl(session).get_by_id(assigned_id)
        assert completed is not None and completed.status is OrderStatus.COMPLETED
        courier = await CourierRepositoryImpl(session).get_by_id(nearest.id)
        assert courier is not None
        assert not courier.assignments
