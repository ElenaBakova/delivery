from collections.abc import AsyncIterator
from contextvars import ContextVar
from uuid import UUID

from fastapi import HTTPException, Request, status
from microarch.delivery.core.application.commands.complete_order_command import (
    CompleteOrderCommand,
)
from microarch.delivery.core.application.commands.complete_order_command_handler import (
    CompleteOrderCommandHandler,
)
from microarch.delivery.core.application.commands.create_courier_command import (
    CreateCourierCommand,
)
from microarch.delivery.core.application.commands.create_courier_command_handler import (
    CreateCourierCommandHandler,
)
from microarch.delivery.core.application.commands.create_order_command import (
    CreateOrderCommand,
)
from microarch.delivery.core.application.commands.create_order_command_handler import (
    CreateOrderCommandHandler,
)
from microarch.delivery.core.application.commands.move_courier_command import (
    MoveCourierCommand,
)
from microarch.delivery.core.application.commands.move_courier_command_handler import (
    MoveCourierCommandHandler,
)
from microarch.delivery.core.application.queries.get_all_couriers_query_handler import (
    GetAllCouriersQueryHandler,
)
from microarch.delivery.core.application.queries.get_not_completed_orders_query_handler import (
    GetNotCompletedOrdersQueryHandler,
)
from microarch.delivery.core.domain.model.location.location import (
    Location as DomainLocation,
)
from starlette.datastructures import State

from ..api.complete_order_api_base import BaseCompleteOrderApi
from ..api.create_courier_api_base import BaseCreateCourierApi
from ..api.create_order_api_base import BaseCreateOrderApi
from ..api.get_couriers_api_base import BaseGetCouriersApi
from ..api.get_orders_api_base import BaseGetOrdersApi
from ..api.move_courier_api_base import BaseMoveCourierApi
from ..model.courier import Courier
from ..model.create_courier_response import CreateCourierResponse
from ..model.create_order_response import CreateOrderResponse
from ..model.location import Location
from ..model.new_courier import NewCourier
from ..model.new_order import NewOrder
from ..model.order import Order
from .command_result import check_result

_request_app_state: ContextVar[State] = ContextVar("delivery_http_app_state")

_CREATE_ORDER_GEO_ERROR_STATUS = {
    "geo.location.invalid": status.HTTP_502_BAD_GATEWAY,
    "geo.location.missing": status.HTTP_502_BAD_GATEWAY,
    "geo.rpc.failed": status.HTTP_502_BAD_GATEWAY,
    "geo.unavailable": status.HTTP_503_SERVICE_UNAVAILABLE,
    "geo.timeout": status.HTTP_504_GATEWAY_TIMEOUT,
}


async def bind_controller_use_cases(request: Request) -> AsyncIterator[None]:
    """Supply use cases to controllers the generated routes construct without arguments."""
    token = _request_app_state.set(request.app.state)
    try:
        yield
    finally:
        _request_app_state.reset(token)


class CompleteOrderController(BaseCompleteOrderApi):
    def __init__(self, handler: CompleteOrderCommandHandler | None = None) -> None:
        self._handler: CompleteOrderCommandHandler = (
            handler if handler is not None else _request_app_state.get().complete_order
        )

    async def complete_order(self, courierId: UUID, orderId: UUID) -> None:
        command = CompleteOrderCommand(order_id=orderId, courier_id=courierId)
        check_result(await self._handler.handle(command))


class CreateCourierController(BaseCreateCourierApi):
    def __init__(self, handler: CreateCourierCommandHandler | None = None) -> None:
        self._handler: CreateCourierCommandHandler = (
            handler if handler is not None else _request_app_state.get().create_courier
        )

    async def create_courier(self, new_courier: NewCourier) -> CreateCourierResponse:
        try:
            command = CreateCourierCommand(name=new_courier.name)
        except ValueError as error:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

        result = await self._handler.handle(command)
        return CreateCourierResponse(courierId=check_result(result))


class CreateOrderController(BaseCreateOrderApi):
    def __init__(self, handler: CreateOrderCommandHandler | None = None) -> None:
        self._handler: CreateOrderCommandHandler = (
            handler if handler is not None else _request_app_state.get().create_order
        )

    async def create_order(self, new_order: NewOrder) -> CreateOrderResponse:
        try:
            command = CreateOrderCommand(
                order_id=new_order.id,
                country=new_order.address.country,
                city=new_order.address.city,
                street=new_order.address.street,
                house=new_order.address.house,
                apartment=new_order.address.apartment,
                volume=new_order.volume,
            )
        except ValueError as error:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

        result = await self._handler.handle(command)
        if result.is_failure:
            geo_status = _CREATE_ORDER_GEO_ERROR_STATUS.get(result.error.code)
            if geo_status is not None:
                raise HTTPException(geo_status, detail=result.error.message)
        check_result(result)
        return CreateOrderResponse(orderId=command.order_id)


class GetCouriersController(BaseGetCouriersApi):
    def __init__(self, handler: GetAllCouriersQueryHandler | None = None) -> None:
        self._handler: GetAllCouriersQueryHandler = (
            handler if handler is not None else _request_app_state.get().get_all_couriers
        )

    async def get_couriers(self) -> list[Courier]:
        couriers = await self._handler.handle()
        return [
            Courier(
                id=courier.id,
                name=courier.name,
                location=Location(x=courier.x, y=courier.y),
            )
            for courier in couriers
        ]


class GetOrdersController(BaseGetOrdersApi):
    def __init__(self, handler: GetNotCompletedOrdersQueryHandler | None = None) -> None:
        self._handler: GetNotCompletedOrdersQueryHandler = (
            handler
            if handler is not None
            else _request_app_state.get().get_not_completed_orders
        )

    async def get_orders(self) -> list[Order]:
        orders = await self._handler.handle()
        return [
            Order(id=order.id, location=Location(x=order.x, y=order.y))
            for order in orders
        ]


class MoveCourierController(BaseMoveCourierApi):
    def __init__(self, handler: MoveCourierCommandHandler | None = None) -> None:
        self._handler: MoveCourierCommandHandler = (
            handler if handler is not None else _request_app_state.get().move_courier
        )

    async def move_courier(self, courierId: UUID, location: Location) -> None:
        try:
            new_location = DomainLocation(x=location.x, y=location.y)
        except ValueError as error:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=str(error)) from error

        command = MoveCourierCommand(courier_id=courierId, new_location=new_location)
        check_result(await self._handler.handle(command))
