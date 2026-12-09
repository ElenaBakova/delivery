from uuid import UUID

from fastapi.testclient import TestClient


def test_complete_order(client: TestClient, courier_id: UUID, order_id: UUID) -> None:
    response = client.post(f"/api/v1/couriers/{courier_id}/orders/{order_id}/complete")

    assert response.status_code == 200
    assert response.content == b""
