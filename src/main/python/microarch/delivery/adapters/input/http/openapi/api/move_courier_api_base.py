# coding: utf-8

from typing import Any, ClassVar
from uuid import UUID

from ..model.location import Location


class BaseMoveCourierApi:
    subclasses: ClassVar[tuple[type["BaseMoveCourierApi"], ...]] = ()

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        BaseMoveCourierApi.subclasses = BaseMoveCourierApi.subclasses + (cls,)

    async def move_courier(
        self,
        courierId: UUID,
        location: Location,
    ) -> None:
        """Позволяет переместить курьера"""
        raise NotImplementedError
