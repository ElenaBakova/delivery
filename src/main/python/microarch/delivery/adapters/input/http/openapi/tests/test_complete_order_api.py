from unittest.mock import Mock
from uuid import UUID

from fastapi.testclient import TestClient

from libs.errs import Error, Result
from microarch.delivery.core.application.commands.complete_order_command import CompleteOrderCommand


def test_complete_order(
    client: TestClient, use_cases: Mock, courier_id: UUID, order_id: UUID
) -> None:
    response = client.post(f"/api/v1/couriers/{courier_id}/orders/{order_id}/complete")

    assert response.status_code == 200
    assert response.content == b""
    use_cases.complete_order.handle.assert_awaited_once_with(
        CompleteOrderCommand(order_id=order_id, courier_id=courier_id)
    )


def test_complete_order_conflict(
    client: TestClient, use_cases: Mock, courier_id: UUID, order_id: UUID
) -> None:
    message = "Only an assigned order can be completed."
    use_cases.complete_order.handle.return_value = Result.failure(
        Error.of("order.not.assigned", message)
    )

    response = client.post(f"/api/v1/couriers/{courier_id}/orders/{order_id}/complete")

    assert response.status_code == 409
    assert response.json() == {"code": 409, "message": message}
