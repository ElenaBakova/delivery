from uuid import UUID

from libs.errs import Error, Result
from microarch.delivery.core.domain.model.courier.courier import Courier
from microarch.delivery.core.domain.model.location.location import Location
from microarch.delivery.core.ports.courier_repository import CourierRepository

from .create_courier_command import CreateCourierCommand
from .create_courier_command_handler import CreateCourierCommandHandler


class CreateCourierCommandHandlerImpl(CreateCourierCommandHandler):
    def __init__(self, couriers: CourierRepository) -> None:
        self._couriers = couriers

    async def handle(self, command: CreateCourierCommand) -> Result[UUID, Error]:
        courier = Courier(command.name, Location.random())
        self._couriers.add(courier)
        await self._couriers.commit()
        return Result.success(courier.id)
