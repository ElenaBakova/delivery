from unittest.mock import Mock
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from libs.errs import Error, Result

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


@pytest.mark.parametrize(
    ("error_code", "status_code"),
    [
        ("order.already.exists", 409),
        ("geo.location.missing", 502),
        ("geo.location.invalid", 502),
        ("geo.rpc.failed", 502),
        ("geo.unavailable", 503),
        ("geo.timeout", 504),
    ],
)
def test_create_order_reports_failure(
    client: TestClient,
    use_cases: Mock,
    order_id: UUID,
    error_code: str,
    status_code: int,
) -> None:
    use_cases.create_order.handle.return_value = Result.failure(
        Error.of(error_code, "Order could not be created.")
    )
    order = NewOrder(
        id=order_id,
        address=Address(
            country="UK", city="London", street="Main Street", house="1", apartment="2"
        ),
        volume=2,
    )

    response = client.post("/api/v1/orders", json=order.model_dump(mode="json"))

    assert response.status_code == status_code
    assert response.json() == {"code": status_code, "message": "Order could not be created."}
