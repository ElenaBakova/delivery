from unittest.mock import Mock
from uuid import UUID

from fastapi.testclient import TestClient


def test_get_couriers(client: TestClient, use_cases: Mock, courier_id: UUID) -> None:
    response = client.get("/api/v1/couriers")

    assert response.status_code == 200
    assert response.json() == [
        {"id": str(courier_id), "name": "Sam", "location": {"x": 1, "y": 2}}
    ]
    use_cases.get_all_couriers.handle.assert_awaited_once_with()
