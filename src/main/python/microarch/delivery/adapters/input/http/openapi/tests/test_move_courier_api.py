from uuid import UUID

from fastapi.testclient import TestClient


def test_move_courier(client: TestClient, courier_id: UUID) -> None:
    response = client.post(f"/api/v1/couriers/{courier_id}/move", json={"x": 0, "y": 2})

    assert response.status_code == 200
    assert response.content == b""
