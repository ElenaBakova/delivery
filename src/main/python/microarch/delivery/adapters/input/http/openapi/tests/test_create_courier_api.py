from unittest.mock import Mock
from uuid import UUID

from fastapi.testclient import TestClient

from microarch.delivery.adapters.input.http.openapi.model.create_courier_response import CreateCourierResponse
from microarch.delivery.core.application.commands.create_courier_command import CreateCourierCommand


def test_create_courier(client: TestClient, use_cases: Mock, courier_id: UUID) -> None:
    response = client.post("/api/v1/couriers", json={"name": "Sam"})

    assert response.status_code == 201
    assert response.json() == {"courierId": str(courier_id)}
    use_cases.create_courier.handle.assert_awaited_once_with(
        CreateCourierCommand(name="Sam")
    )

    created = CreateCourierResponse.model_validate_json(response.content)
    assert CreateCourierResponse.from_json(created.to_json()) == created


def test_create_courier_requires_name(client: TestClient, use_cases: Mock) -> None:
    response = client.post("/api/v1/couriers", json={})

    assert response.status_code == 400
    assert response.json()["code"] == 400
    use_cases.create_courier.handle.assert_not_called()
