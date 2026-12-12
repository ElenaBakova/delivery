from uuid import UUID

from microarch.delivery.core.domain.model.courier.assignment import (
    Assignment,
    AssignmentStatus,
)
from microarch.delivery.core.domain.model.courier.courier import Courier
from microarch.delivery.core.domain.model.location.location import Location
from microarch.delivery.core.domain.model.volume.volume import Volume
from microarch.delivery.core.ports.courier_repository import CourierRepository
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import AssignmentRow, CourierRow


class CourierRepositoryImpl(CourierRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    def add(self, courier: Courier) -> None:
        row = CourierRow(id=courier.id)
        self._write_state(row, courier)
        self._session.add(row)

    async def update(self, courier: Courier) -> None:
        row = await self._session.get(CourierRow, courier.id)
        if row is None:
            raise LookupError(f"Courier {courier.id} not found")
        self._write_state(row, courier)

    async def get_by_id(self, courier_id: UUID) -> Courier | None:
        row = await self._session.get(CourierRow, courier_id)
        return self._to_domain(row) if row is not None else None

    async def get_all(self) -> list[Courier]:
        rows = await self._session.scalars(select(CourierRow))
        return [self._to_domain(row) for row in rows]

    async def commit(self) -> None:
        await self._session.commit()

    @staticmethod
    def _write_state(row: CourierRow, courier: Courier) -> None:
        row.name = courier.name
        row.x = courier.location.x
        row.y = courier.location.y
        row.max_volume = courier.max_volume.value

        existing = {assignment.id: assignment for assignment in row.assignments}
        assignments: list[AssignmentRow] = []
        for position, assignment in enumerate(courier.assignments):
            assignment_row = existing.get(assignment.id)
            if assignment_row is None:
                assignment_row = AssignmentRow(id=assignment.id)
            assignment_row.order_id = assignment.order_id
            assignment_row.x = assignment.location.x
            assignment_row.y = assignment.location.y
            assignment_row.volume = assignment.volume.value
            assignment_row.status = assignment.status.value
            assignment_row.position = position
            assignments.append(assignment_row)
        row.assignments = assignments

    @staticmethod
    def _to_domain(row: CourierRow) -> Courier:
        return Courier.restore(
            row.id,
            row.name,
            Location(row.x, row.y),
            Volume(row.max_volume),
            (
                Assignment.restore(
                    assignment.id,
                    assignment.order_id,
                    Volume(assignment.volume),
                    Location(assignment.x, assignment.y),
                    AssignmentStatus(assignment.status),
                )
                for assignment in row.assignments
            ),
        )
