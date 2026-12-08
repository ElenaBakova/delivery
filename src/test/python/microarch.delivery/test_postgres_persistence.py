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
from sqlalchemy.orm import Session, sessionmaker


@pytest.fixture
def open_uow(postgres_sessions: sessionmaker[Session]) -> OpenUnitOfWork:
    return partial(open_unit_of_work, postgres_sessions)


def test_order_repository_restores_orders_and_filters_by_status(open_uow):
    order = Order(uuid4(), Location(3, 4), Volume(10))
    other = Order(uuid4(), Location(7, 8), Volume(5))
    with open_uow() as uow:
        assert uow.orders.get_by_id(order.id) is None
        assert uow.orders.get_one_created() is None
        uow.orders.add(order)
        uow.orders.add(other)
        uow.commit()

    with open_uow() as uow:
        restored = uow.orders.get_by_id(order.id)
        assert restored is not None
        assert restored.location == Location(3, 4)
        assert restored.volume == Volume(10)
        assert restored.status is OrderStatus.CREATED
        restored.change_order_status(OrderStatus.ASSIGNED)
        uow.orders.update(restored)
        uow.commit()

    with open_uow() as uow:
        created = uow.orders.get_one_created()
        assert created is not None
        assert created.id == other.id
        assert [assigned.id for assigned in uow.orders.get_all_assigned()] == [order.id]


def test_courier_repository_restores_assignments_and_saves_completion(open_uow):
    order = Order(uuid4(), Location(5, 5), Volume(20))
    courier = Courier("Near", Location(5, 4))
    other = Courier("Far", Location(9, 9))
    courier.assign_order(order)
    assignment_id = courier.assignments[0].id
    order.change_order_status(OrderStatus.ASSIGNED)
    with open_uow() as uow:
        assert uow.couriers.get_by_id(courier.id) is None
        uow.couriers.add(courier)
        uow.couriers.add(other)
        uow.orders.add(order)
        uow.commit()

    next_order = Order(uuid4(), Location(5, 5), Volume(1))
    with open_uow() as uow:
        assert {saved.id for saved in uow.couriers.get_all()} == {courier.id, other.id}
        restored = uow.couriers.get_by_id(courier.id)
        assert restored is not None
        assert restored.name == "Near"
        assert [assignment.id for assignment in restored.assignments] == [assignment_id]
        assert not restored.can_take_new(next_order)
        restored.complete_assignment(order.id)
        restored.move(Location(5, 5))
        uow.couriers.update(restored)
        order.change_order_status(OrderStatus.COMPLETED)
        uow.orders.update(order)
        uow.commit()

    with open_uow() as uow:
        restored = uow.couriers.get_by_id(courier.id)
        assert restored is not None
        assert restored.location == Location(5, 5)
        assert not restored.assignments
        assert restored.can_take_new(next_order)
        assert not uow.orders.get_all_assigned()


def test_unit_of_work_rolls_back_both_aggregates_when_commit_fails(open_uow):
    order = Order(uuid4(), Location(5, 5), Volume(5))
    courier = Courier("Courier", Location(5, 4))
    unsaved_order = Order(uuid4(), Location(5, 5), Volume(5))
    with open_uow() as uow:
        uow.orders.add(order)
        uow.couriers.add(courier)
        uow.commit()

    with pytest.raises(IntegrityError):
        with open_uow() as uow:
            order.change_order_status(OrderStatus.ASSIGNED)
            uow.orders.update(order)
            courier.assign_order(order)
            courier.assign_order(unsaved_order)
            uow.couriers.update(courier)
            uow.commit()

    with open_uow() as uow:
        restored_order = uow.orders.get_by_id(order.id)
        restored_courier = uow.couriers.get_by_id(courier.id)
        assert restored_order is not None
        assert restored_order.status is OrderStatus.CREATED
        assert restored_courier is not None
        assert not restored_courier.assignments
