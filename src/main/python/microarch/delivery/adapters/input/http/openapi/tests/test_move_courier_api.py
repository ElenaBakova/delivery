from unittest.mock import Mock
from uuid import UUID

from fastapi.testclient import TestClient

from microarch.delivery.core.application.commands.move_courier_command import MoveCourierCommand
from microarch.delivery.core.domain.model.location.location import Location


def test_move_courier(client: TestClient, use_cases: Mock, courier_id: UUID) -> None:
    response = client.post(f"/api/v1/couriers/{courier_id}/move", json={"x": 1, "y": 2})

    assert response.status_code == 200
    assert response.content == b""
    use_cases.move_courier.handle.assert_awaited_once_with(
        MoveCourierCommand(courier_id=courier_id, new_location=Location(x=1, y=2))
    )


def test_move_courier_rejects_out_of_bounds_location(
    client: TestClient, use_cases: Mock, courier_id: UUID
) -> None:
    response = client.post(f"/api/v1/couriers/{courier_id}/move", json={"x": 0, "y": 2})

    assert response.status_code == 400
    assert response.json()["code"] == 400
    use_cases.move_courier.handle.assert_not_called()
