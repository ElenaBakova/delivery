# coding: utf-8

from typing import Any, ClassVar

from ..model.courier import Courier


class BaseGetCouriersApi:
    subclasses: ClassVar[tuple[type["BaseGetCouriersApi"], ...]] = ()

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        BaseGetCouriersApi.subclasses = BaseGetCouriersApi.subclasses + (cls,)

    async def get_couriers(self) -> list[Courier]:
        """Позволяет получить всех курьеров"""
        raise NotImplementedError
