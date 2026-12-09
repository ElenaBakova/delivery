from uuid import UUID

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from microarch.delivery.adapters.input.http.openapi.api import (
    complete_order_api,
    create_courier_api,
    create_order_api,
    get_couriers_api,
    get_orders_api,
    move_courier_api,
)
from microarch.delivery.adapters.input.http.openapi.api.complete_order_api_base import BaseCompleteOrderApi
from microarch.delivery.adapters.input.http.openapi.api.create_courier_api_base import BaseCreateCourierApi
from microarch.delivery.adapters.input.http.openapi.api.create_order_api_base import BaseCreateOrderApi
from microarch.delivery.adapters.input.http.openapi.api.get_couriers_api_base import BaseGetCouriersApi
from microarch.delivery.adapters.input.http.openapi.api.get_orders_api_base import BaseGetOrdersApi
from microarch.delivery.adapters.input.http.openapi.api.move_courier_api_base import BaseMoveCourierApi
from microarch.delivery.adapters.input.http.openapi.model.courier import Courier
from microarch.delivery.adapters.input.http.openapi.model.create_courier_response import CreateCourierResponse
from microarch.delivery.adapters.input.http.openapi.model.create_order_response import CreateOrderResponse
from microarch.delivery.adapters.input.http.openapi.model.location import Location
from microarch.delivery.adapters.input.http.openapi.model.new_courier import NewCourier
from microarch.delivery.adapters.input.http.openapi.model.new_order import NewOrder
from microarch.delivery.adapters.input.http.openapi.model.order import Order


@pytest.fixture
def courier_id() -> UUID:
    return UUID("38400000-8cf0-11bd-b23e-10b96e4ef00d")


@pytest.fixture
def order_id() -> UUID:
    return UUID("38400000-8cf0-11bd-b23e-10b96e4ef00e")


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch, courier_id: UUID, order_id: UUID) -> TestClient:
    for api_base in (
        BaseCompleteOrderApi,
        BaseCreateCourierApi,
        BaseCreateOrderApi,
        BaseGetCouriersApi,
        BaseGetOrdersApi,
        BaseMoveCourierApi,
    ):
        monkeypatch.setattr(api_base, "subclasses", ())

    class CompleteOrderApi(BaseCompleteOrderApi):
        async def complete_order(self, courierId: UUID, orderId: UUID) -> None:
            assert courierId == courier_id
            assert orderId == order_id

    class CreateCourierApi(BaseCreateCourierApi):
        async def create_courier(self, new_courier: NewCourier) -> CreateCourierResponse:
            assert new_courier.name == "Sam"
            return CreateCourierResponse(courierId=courier_id)

    class CreateOrderApi(BaseCreateOrderApi):
        async def create_order(self, new_order: NewOrder) -> CreateOrderResponse:
            assert new_order.address.city == "London"
            assert new_order.volume == 2
            return CreateOrderResponse(orderId=new_order.id)

    class GetCouriersApi(BaseGetCouriersApi):
        async def get_couriers(self) -> list[Courier]:
            return [Courier(id=courier_id, name="Sam", location=Location(x=1, y=2))]

    class GetOrdersApi(BaseGetOrdersApi):
        async def get_orders(self) -> list[Order]:
            return [Order(id=order_id, location=Location(x=1, y=2))]

    class MoveCourierApi(BaseMoveCourierApi):
        async def move_courier(self, courierId: UUID, location: Location) -> None:
            assert courierId == courier_id
            assert location == Location(x=0, y=2)

    app = FastAPI()
    for api in (
        complete_order_api,
        create_courier_api,
        create_order_api,
        get_couriers_api,
        get_orders_api,
        move_courier_api,
    ):
        app.include_router(api.router)
    return TestClient(app)
