# coding: utf-8

import importlib
import pkgutil

from fastapi import APIRouter, HTTPException

from .. import impl
from ..model.error import Error
from ..model.order import Order
from .get_orders_api_base import BaseGetOrdersApi

router = APIRouter()

for module in pkgutil.iter_modules(impl.__path__, impl.__name__ + "."):
    importlib.import_module(module.name)


@router.get(
    "/api/v1/orders/active",
    operation_id="GetOrders",
    responses={
        200: {"model": list[Order], "description": "Успешный ответ"},
        400: {"model": Error, "description": "Некорректные параметры запроса"},
        500: {"model": Error, "description": "Внутренняя ошибка сервиса"},
    },
    tags=["GetOrders"],
    summary="Получить все незавершенные заказы",
    response_model_by_alias=True,
)
async def get_orders() -> list[Order]:
    """Позволяет получить все незавершенные заказы"""
    if not BaseGetOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseGetOrdersApi.subclasses[0]().get_orders()
