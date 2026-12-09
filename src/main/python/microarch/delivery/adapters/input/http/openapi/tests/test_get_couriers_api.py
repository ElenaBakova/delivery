from uuid import UUID

from fastapi.testclient import TestClient


def test_get_couriers(client: TestClient, courier_id: UUID) -> None:
    response = client.get("/api/v1/couriers")

    assert response.status_code == 200
    assert response.json() == [
        {"id": str(courier_id), "name": "Sam", "location": {"x": 1, "y": 2}}
    ]
