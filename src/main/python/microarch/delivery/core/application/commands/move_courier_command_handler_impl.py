from libs.errs import Error, GeneralErrors, Result
from microarch.delivery.core.ports.courier_repository import CourierRepository

from .move_courier_command import MoveCourierCommand
from .move_courier_command_handler import MoveCourierCommandHandler


class MoveCourierCommandHandlerImpl(MoveCourierCommandHandler):
    def __init__(self, couriers: CourierRepository) -> None:
        self._couriers = couriers

    async def handle(self, command: MoveCourierCommand) -> Result[None, Error]:
        courier = await self._couriers.get_by_id(command.courier_id)
        if courier is None:
            return Result.failure(GeneralErrors.not_found("Courier", command.courier_id))

        try:
            courier.move(command.new_location)
        except ValueError as error:
            return Result.failure(Error.of("courier.cannot.move", str(error)))

        await self._couriers.update(courier)
        await self._couriers.commit()
        return Result.success()
