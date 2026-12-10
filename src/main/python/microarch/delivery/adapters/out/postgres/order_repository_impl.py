from uuid import UUID

from microarch.delivery.core.domain.model.location.location import Location
from microarch.delivery.core.domain.model.order.order import Order
from microarch.delivery.core.domain.model.order.order_status import OrderStatus
from microarch.delivery.core.domain.model.volume.volume import Volume
from microarch.delivery.core.ports.order_repository import OrderRepository
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import OrderRow


class OrderRepositoryImpl(OrderRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def add(self, order: Order) -> None:
        row = OrderRow(id=order.id)
        self._write_state(row, order)
        self._session.add(row)

    async def update(self, order: Order) -> None:
        row = await self._session.get(OrderRow, order.id)
        if row is None:
            raise LookupError(f"Order {order.id} not found")
        self._write_state(row, order)

    async def get_by_id(self, order_id: UUID) -> Order | None:
        row = await self._session.get(OrderRow, order_id)
        return self._to_domain(row) if row is not None else None

    async def get_one_created(self) -> Order | None:
        query = (
            select(OrderRow)
            .where(OrderRow.status == OrderStatus.CREATED.value)
            .limit(1)
        )
        row = (await self._session.scalars(query)).first()
        return self._to_domain(row) if row is not None else None

    async def get_all_assigned(self) -> list[Order]:
        query = select(OrderRow).where(OrderRow.status == OrderStatus.ASSIGNED.value)
        rows = await self._session.scalars(query)
        return [self._to_domain(row) for row in rows]

    async def get_not_completed_orders(self) -> list[Order]:
        query = select(OrderRow).where(OrderRow.status != OrderStatus.COMPLETED.value)
        rows = await self._session.scalars(query)
        return [self._to_domain(row) for row in rows]

    async def commit(self) -> None:
        await self._session.commit()

    @staticmethod
    def _write_state(row: OrderRow, order: Order) -> None:
        row.x = order.location.x
        row.y = order.location.y
        row.volume = order.volume.value
        row.status = order.status.value

    @staticmethod
    def _to_domain(row: OrderRow) -> Order:
        return Order.restore(
            row.id, Location(row.x, row.y), Volume(row.volume), OrderStatus(row.status)
        )
