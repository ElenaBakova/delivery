import uuid
from collections.abc import Iterable
from typing import Self

from microarch.delivery.core.domain.model.courier.assignment import Assignment
from microarch.delivery.core.domain.model.location.location import Location
from microarch.delivery.core.domain.model.order.order import Order
from microarch.delivery.core.domain.model.volume.volume import Volume


class CourierCapacityError(ValueError):
    """The courier does not have room for the order."""


class Courier:
    def __init__(self, name: str, location: Location) -> None:
        if not isinstance(location, Location) or not isinstance(name, str):
            raise TypeError("argument is not assignable to the field")

        if name == "":
            raise ValueError("name can't be empty")

        self.__id = uuid.uuid4()
        self.__name = name
        self.__location = location
        self.__max_volume = Volume(20)
        self.__assignments: list[Assignment] = []

    @classmethod
    def restore(
        cls,
        courier_id: uuid.UUID,
        name: str,
        location: Location,
        max_volume: Volume,
        assignments: Iterable[Assignment],
    ) -> Self:
        courier = cls(name, location)
        courier.__id = courier_id
        courier.__max_volume = max_volume
        courier.__assignments = list(assignments)
        return courier

    @property
    def id(self) -> uuid.UUID:
        return self.__id

    @property
    def name(self) -> str:
        return self.__name

    @property
    def location(self) -> Location:
        return self.__location

    @property
    def max_volume(self) -> Volume:
        return self.__max_volume

    @property
    def assignments(self) -> tuple[Assignment, ...]:
        return tuple(self.__assignments)

    def count_distance_to_order(self, order: Order) -> int:
        return self.__location.distance(order.location)

    def can_take_new(self, order: Order) -> bool:
        total_volume = sum(
            (assignment.volume for assignment in self.__assignments), order.volume
        )

        return total_volume <= self.__max_volume

    def assign_order(self, order: Order) -> None:
        if not self.can_take_new(order):
            raise CourierCapacityError("can't take more orders")

        new_assignment = Assignment(order.id, order.volume, order.location)
        self.__assignments.append(new_assignment)

    def _find_assignment(self, order_id: uuid.UUID) -> Assignment | None:
        return next(
            (
                assignment
                for assignment in self.__assignments
                if assignment.order_id == order_id
            ),
            None,
        )

    def complete_assignment(self, order_id: uuid.UUID) -> None:
        if not isinstance(order_id, uuid.UUID):
            raise TypeError("order_id must be a UUID")

        assignment = self._find_assignment(order_id)
        if assignment is None:
            raise ValueError("order is not assigned to that courier")

        assignment.complete(self.__location)
        self.__assignments.remove(assignment)

    def move(self, new_location: Location) -> None:
        if not isinstance(new_location, Location):
            raise TypeError("new_location must be a Location")

        if self.__location != new_location and (
            not self.__location.is_adjacent(new_location)
        ):
            raise ValueError("courier can't move more than one step")

        self.__location = new_location
