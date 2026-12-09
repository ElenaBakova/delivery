# coding: utf-8

from typing import Any, ClassVar

from ..model.create_order_response import CreateOrderResponse
from ..model.new_order import NewOrder


class BaseCreateOrderApi:
    subclasses: ClassVar[tuple[type["BaseCreateOrderApi"], ...]] = ()

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        BaseCreateOrderApi.subclasses = BaseCreateOrderApi.subclasses + (cls,)

    async def create_order(
        self,
        new_order: NewOrder,
    ) -> CreateOrderResponse:
        """Позволяет создать заказ с целью тестирования"""
        raise NotImplementedError
