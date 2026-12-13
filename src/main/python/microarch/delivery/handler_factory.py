from collections.abc import Awaitable, Callable
from functools import partial
from typing import Generic, ParamSpec, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from .adapters.out.postgres.courier_repository_impl import CourierRepositoryImpl
from .adapters.out.postgres.order_repository_impl import OrderRepositoryImpl
from .adapters.out.postgres.unit_of_work import open_unit_of_work
from .core.application.commands.assign_order_to_courier_command_handler import (
    AssignOrderToCourierCommandHandler,
)
from .core.application.commands.assign_order_to_courier_command_handler_impl import (
    AssignOrderToCourierCommandHandlerImpl,
)
from .core.application.commands.complete_order_command_handler import (
    CompleteOrderCommandHandler,
)
from .core.application.commands.complete_order_command_handler_impl import (
    CompleteOrderCommandHandlerImpl,
)
from .core.application.commands.create_courier_command_handler import (
    CreateCourierCommandHandler,
)
from .core.application.commands.create_courier_command_handler_impl import (
    CreateCourierCommandHandlerImpl,
)
from .core.application.commands.create_order_command_handler import (
    CreateOrderCommandHandler,
)
from .core.application.commands.create_order_command_handler_impl import (
    CreateOrderCommandHandlerImpl,
)
from .core.application.commands.move_courier_command_handler import (
    MoveCourierCommandHandler,
)
from .core.application.commands.move_courier_command_handler_impl import (
    MoveCourierCommandHandlerImpl,
)
from .core.application.dispatch_order_handler import DispatchOrderHandler
from .core.application.queries.get_all_couriers_query_handler import (
    GetAllCouriersQueryHandler,
)
from .core.application.queries.get_all_couriers_query_handler_impl import (
    GetAllCouriersQueryHandlerImpl,
)
from .core.application.queries.get_not_completed_orders_query_handler import (
    GetNotCompletedOrdersQueryHandler,
)
from .core.application.queries.get_not_completed_orders_query_handler_impl import (
    GetNotCompletedOrdersQueryHandlerImpl,
)
from .core.domain.services.order_dispatch_service import OrderDispatchService
from .core.ports.geo_client import GeoClient

Parameters = ParamSpec("Parameters")
Response = TypeVar("Response")


class _SessionHandler(Generic[Parameters, Response]):
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        bind: Callable[[AsyncSession], Callable[Parameters, Awaitable[Response]]],
    ) -> None:
        self._session_factory = session_factory
        self._bind = bind

    async def handle(
        self, *args: Parameters.args, **kwargs: Parameters.kwargs
    ) -> Response:
        async with self._session_factory() as session:
            return await self._bind(session)(*args, **kwargs)


class HandlerFactory:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory
        self._open_unit_of_work = partial(open_unit_of_work, session_factory)
        self._dispatch_service = OrderDispatchService()

    def dispatch_order(self) -> DispatchOrderHandler:
        return DispatchOrderHandler(self._open_unit_of_work, self._dispatch_service)

    def assign_order_to_courier(self) -> AssignOrderToCourierCommandHandler:
        return AssignOrderToCourierCommandHandlerImpl(
            self._open_unit_of_work, self._dispatch_service
        )

    def complete_order(self) -> CompleteOrderCommandHandler:
        return CompleteOrderCommandHandlerImpl(self._open_unit_of_work)

    def create_order(self, geo_client: GeoClient) -> CreateOrderCommandHandler:
        return _SessionHandler(
            self._session_factory,
            lambda session: CreateOrderCommandHandlerImpl(
                OrderRepositoryImpl(session), geo_client
            ).handle,
        )

    def create_courier(self) -> CreateCourierCommandHandler:
        return _SessionHandler(
            self._session_factory,
            lambda session: CreateCourierCommandHandlerImpl(
                CourierRepositoryImpl(session)
            ).handle,
        )

    def move_courier(self) -> MoveCourierCommandHandler:
        return _SessionHandler(
            self._session_factory,
            lambda session: MoveCourierCommandHandlerImpl(
                CourierRepositoryImpl(session)
            ).handle,
        )

    def get_all_couriers(self) -> GetAllCouriersQueryHandler:
        return _SessionHandler(
            self._session_factory,
            lambda session: GetAllCouriersQueryHandlerImpl(
                CourierRepositoryImpl(session)
            ).handle,
        )

    def get_not_completed_orders(self) -> GetNotCompletedOrdersQueryHandler:
        return _SessionHandler(
            self._session_factory,
            lambda session: GetNotCompletedOrdersQueryHandlerImpl(
                OrderRepositoryImpl(session)
            ).handle,
        )
