from unittest.mock import Mock
from uuid import UUID

from fastapi.testclient import TestClient


def test_get_orders(client: TestClient, use_cases: Mock, order_id: UUID) -> None:
    response = client.get("/api/v1/orders/active")

    assert response.status_code == 200
    assert response.json() == [{"id": str(order_id), "location": {"x": 1, "y": 2}}]
    use_cases.get_not_completed_orders.handle.assert_awaited_once_with()
