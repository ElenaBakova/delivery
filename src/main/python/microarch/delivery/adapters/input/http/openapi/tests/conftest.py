from unittest.mock import AsyncMock, Mock
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from libs.errs import Result
from microarch.delivery.core.application.queries.get_all_couriers_query_handler import (
    CourierSummary,
)
from microarch.delivery.core.application.queries.get_not_completed_orders_query_handler import (
    NotCompletedOrder,
)
from microarch.delivery.delivery_application import app


@pytest.fixture
def courier_id() -> UUID:
    return UUID("38400000-8cf0-11bd-b23e-10b96e4ef00d")


@pytest.fixture
def order_id() -> UUID:
    return UUID("38400000-8cf0-11bd-b23e-10b96e4ef00e")


@pytest.fixture
def use_cases(monkeypatch: pytest.MonkeyPatch, courier_id: UUID, order_id: UUID) -> Mock:
    use_cases = Mock()
    for name in (
        "complete_order",
        "create_courier",
        "create_order",
        "move_courier",
        "get_all_couriers",
        "get_not_completed_orders",
    ):
        handle = AsyncMock()
        getattr(use_cases, name).handle = handle
        monkeypatch.setattr(getattr(app.state, name), "handle", handle)

    use_cases.complete_order.handle.return_value = Result.success()
    use_cases.create_courier.handle.return_value = Result.success(courier_id)
    use_cases.create_order.handle.return_value = Result.success()
    use_cases.move_courier.handle.return_value = Result.success()
    use_cases.get_all_couriers.handle.return_value = [
        CourierSummary(id=courier_id, name="Sam", x=1, y=2)
    ]
    use_cases.get_not_completed_orders.handle.return_value = [
        NotCompletedOrder(id=order_id, x=1, y=2)
    ]
    return use_cases


@pytest.fixture
def client(use_cases: Mock) -> TestClient:
    return TestClient(app)
