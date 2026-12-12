# coding: utf-8

from typing import Any, ClassVar

from ..model.create_courier_response import CreateCourierResponse
from ..model.new_courier import NewCourier


class BaseCreateCourierApi:
    subclasses: ClassVar[tuple[type["BaseCreateCourierApi"], ...]] = ()

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        BaseCreateCourierApi.subclasses = BaseCreateCourierApi.subclasses + (cls,)

    async def create_courier(
        self,
        new_courier: NewCourier,
    ) -> CreateCourierResponse:
        """Позволяет добавить курьера"""
        raise NotImplementedError
