from unittest.mock import Mock
from uuid import UUID

from fastapi.testclient import TestClient

from microarch.delivery.adapters.input.http.openapi.model.address import Address
from microarch.delivery.adapters.input.http.openapi.model.new_order import NewOrder
from microarch.delivery.core.application.commands.create_order_command import CreateOrderCommand


def test_create_order(client: TestClient, use_cases: Mock, order_id: UUID) -> None:
    order = NewOrder(
        id=order_id,
        address=Address(
            country="UK", city="London", street="Main Street", house="1", apartment="2"
        ),
        volume=2,
    )
    payload = order.to_json()
    assert NewOrder.from_json(payload) == order

    response = client.post(
        "/api/v1/orders", content=payload, headers={"Content-Type": "application/json"}
    )

    assert response.status_code == 201
    assert response.json() == {"orderId": str(order_id)}
    use_cases.create_order.handle.assert_awaited_once_with(
        CreateOrderCommand(
            order_id=order_id,
            country="UK",
            city="London",
            street="Main Street",
            house="1",
            apartment="2",
            volume=2,
        )
    )
