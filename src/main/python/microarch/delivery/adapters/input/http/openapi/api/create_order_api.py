# coding: utf-8

import importlib
import pkgutil
from typing import Annotated

from fastapi import APIRouter, Body, HTTPException

from .. import impl
from ..model.create_order_response import CreateOrderResponse
from ..model.error import Error
from ..model.new_order import NewOrder
from .create_order_api_base import BaseCreateOrderApi

router = APIRouter()

for module in pkgutil.iter_modules(impl.__path__, impl.__name__ + "."):
    importlib.import_module(module.name)


@router.post(
    "/api/v1/orders",
    operation_id="CreateOrder",
    status_code=201,
    responses={
        201: {"model": CreateOrderResponse, "description": "Заказ успешно создан"},
        400: {"model": Error, "description": "Некорректные параметры запроса"},
        409: {"model": Error, "description": "Конфликт при создании заказа"},
        500: {"model": Error, "description": "Внутренняя ошибка сервиса"},
        502: {"model": Error, "description": "Ошибка ответа Geo"},
        503: {"model": Error, "description": "Geo недоступен"},
        504: {"model": Error, "description": "Превышено время ожидания ответа Geo"},
    },
    tags=["CreateOrder"],
    summary="Создать заказ",
    response_model_by_alias=True,
)
async def create_order(
    new_order: Annotated[NewOrder, Body(description="Новый заказ")],
) -> CreateOrderResponse:
    """Позволяет создать заказ с целью тестирования"""
    if not BaseCreateOrderApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseCreateOrderApi.subclasses[0]().create_order(new_order)
