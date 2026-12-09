from uuid import UUID

from fastapi.testclient import TestClient

from microarch.delivery.adapters.input.http.openapi.model.create_courier_response import CreateCourierResponse


def test_create_courier(client: TestClient, courier_id: UUID) -> None:
    response = client.post("/api/v1/couriers", json={"name": "Sam"})

    assert response.status_code == 201
    assert response.json() == {"courierId": str(courier_id)}

    created = CreateCourierResponse.model_validate_json(response.content)
    assert CreateCourierResponse.from_json(created.to_json()) == created
