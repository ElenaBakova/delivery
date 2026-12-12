# coding: utf-8

from typing import Any, ClassVar
from uuid import UUID


class BaseCompleteOrderApi:
    subclasses: ClassVar[tuple[type["BaseCompleteOrderApi"], ...]] = ()

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        BaseCompleteOrderApi.subclasses = BaseCompleteOrderApi.subclasses + (cls,)

    async def complete_order(
        self,
        courierId: UUID,
        orderId: UUID,
    ) -> None:
        """Позволяет завершить заказ"""
        raise NotImplementedError
