from uuid import UUID

from fastapi.testclient import TestClient


def test_get_orders(client: TestClient, order_id: UUID) -> None:
    response = client.get("/api/v1/orders/active")

    assert response.status_code == 200
    assert response.json() == [{"id": str(order_id), "location": {"x": 1, "y": 2}}]
