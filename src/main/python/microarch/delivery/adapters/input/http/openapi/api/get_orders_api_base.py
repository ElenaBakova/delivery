# coding: utf-8

from typing import Any, ClassVar

from ..model.order import Order


class BaseGetOrdersApi:
    subclasses: ClassVar[tuple[type["BaseGetOrdersApi"], ...]] = ()

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        BaseGetOrdersApi.subclasses = BaseGetOrdersApi.subclasses + (cls,)

    async def get_orders(self) -> list[Order]:
        """Позволяет получить все незавершенные заказы"""
        raise NotImplementedError
