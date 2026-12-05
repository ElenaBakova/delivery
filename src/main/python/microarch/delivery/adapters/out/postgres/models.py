from __future__ import annotations

from uuid import UUID

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class OrderRow(Base):
    __tablename__ = "orders"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    x: Mapped[int]
    y: Mapped[int]
    volume: Mapped[int]
    status: Mapped[str] = mapped_column(String(16), index=True)


class CourierRow(Base):
    __tablename__ = "couriers"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    name: Mapped[str]
    x: Mapped[int]
    y: Mapped[int]
    max_volume: Mapped[int]

    assignments: Mapped[list[AssignmentRow]] = relationship(
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="AssignmentRow.position",
    )


class AssignmentRow(Base):
    __tablename__ = "assignments"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    courier_id: Mapped[UUID] = mapped_column(ForeignKey("couriers.id"), index=True)
    order_id: Mapped[UUID] = mapped_column(
        ForeignKey("orders.id", deferrable=True, initially="DEFERRED")
    )
    x: Mapped[int]
    y: Mapped[int]
    volume: Mapped[int]
    status: Mapped[str] = mapped_column(String(16))
    position: Mapped[int]
