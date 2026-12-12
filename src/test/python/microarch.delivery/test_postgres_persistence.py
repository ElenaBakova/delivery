from functools import partial
from uuid import uuid4

import pytest
from microarch.delivery.adapters.out.postgres.unit_of_work import open_unit_of_work
from microarch.delivery.core.domain.model.courier.courier import Courier
from microarch.delivery.core.domain.model.location.location import Location
from microarch.delivery.core.domain.model.order.order import Order
from microarch.delivery.core.domain.model.order.order_status import OrderStatus
from microarch.delivery.core.domain.model.volume.volume import Volume
from microarch.delivery.core.ports.unit_of_work import OpenUnitOfWork
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

pytestmark = pytest.mark.anyio


@pytest.fixture
def open_uow(postgres_sessions: async_sessionmaker[AsyncSession]) -> OpenUnitOfWork:
    return partial(open_unit_of_work, postgres_sessions)


async def test_order_repository_restores_orders_and_filters_by_status(
    open_uow: OpenUnitOfWork,
) -> None:
    order = Order(uuid4(), Location(3, 4), Volume(10))
    other = Order(uuid4(), Location(7, 8), Volume(5))
    async with open_uow() as uow:
        assert await uow.orders.get_by_id(order.id) is None
        assert await uow.orders.get_one_created() is None
        uow.orders.add(order)
        uow.orders.add(other)
        await uow.commit()

    async with open_uow() as uow:
        restored = await uow.orders.get_by_id(order.id)
        assert restored is not None
        assert restored.location == Location(3, 4)
        assert restored.volume == Volume(10)
        assert restored.status is OrderStatus.CREATED
        restored.change_order_status(OrderStatus.ASSIGNED)
        await uow.orders.update(restored)
        await uow.commit()

    async with open_uow() as uow:
        created = await uow.orders.get_one_created()
        assert created is not None
        assert created.id == other.id
        assert [assigned.id for assigned in await uow.orders.get_all_assigned()] == [order.id]


async def test_courier_repository_restores_assignments_and_saves_completion(
    open_uow: OpenUnitOfWork,
) -> None:
    order = Order(uuid4(), Location(5, 5), Volume(20))
    courier = Courier("Near", Location(5, 4))
    other = Courier("Far", Location(9, 9))
    courier.assign_order(order)
    assignment_id = courier.assignments[0].id
    order.change_order_status(OrderStatus.ASSIGNED)
    async with open_uow() as uow:
        assert await uow.couriers.get_by_id(courier.id) is None
        uow.couriers.add(courier)
        uow.couriers.add(other)
        uow.orders.add(order)
        await uow.commit()

    next_order = Order(uuid4(), Location(5, 5), Volume(1))
    async with open_uow() as uow:
        assert {saved.id for saved in await uow.couriers.get_all()} == {courier.id, other.id}
        restored = await uow.couriers.get_by_id(courier.id)
        assert restored is not None
        assert restored.name == "Near"
        assert [assignment.id for assignment in restored.assignments] == [assignment_id]
        assert not restored.can_take_new(next_order)
        restored.complete_assignment(order.id)
        restored.move(Location(5, 5))
        await uow.couriers.update(restored)
        order.change_order_status(OrderStatus.COMPLETED)
        await uow.orders.update(order)
        await uow.commit()

    async with open_uow() as uow:
        restored = await uow.couriers.get_by_id(courier.id)
        assert restored is not None
        assert restored.location == Location(5, 5)
        assert not restored.assignments
        assert restored.can_take_new(next_order)
        assert not await uow.orders.get_all_assigned()


async def test_unit_of_work_rolls_back_both_aggregates_when_commit_fails(
    open_uow: OpenUnitOfWork,
) -> None:
    order = Order(uuid4(), Location(5, 5), Volume(5))
    courier = Courier("Courier", Location(5, 4))
    unsaved_order = Order(uuid4(), Location(5, 5), Volume(5))
    async with open_uow() as uow:
        uow.orders.add(order)
        uow.couriers.add(courier)
        await uow.commit()

    with pytest.raises(IntegrityError):
        async with open_uow() as uow:
            order.change_order_status(OrderStatus.ASSIGNED)
            await uow.orders.update(order)
            courier.assign_order(order)
            courier.assign_order(unsaved_order)
            await uow.couriers.update(courier)
            await uow.commit()

    async with open_uow() as uow:
        restored_order = await uow.orders.get_by_id(order.id)
        restored_courier = await uow.couriers.get_by_id(courier.id)
        assert restored_order is not None
        assert restored_order.status is OrderStatus.CREATED
        assert restored_courier is not None
        assert not restored_courier.assignments
