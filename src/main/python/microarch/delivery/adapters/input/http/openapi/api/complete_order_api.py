# coding: utf-8

import importlib
import pkgutil
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Path, Response

from .. import impl
from ..model.error import Error
from .complete_order_api_base import BaseCompleteOrderApi

router = APIRouter()

for module in pkgutil.iter_modules(impl.__path__, impl.__name__ + "."):
    importlib.import_module(module.name)


@router.post(
    "/api/v1/couriers/{courierId}/orders/{orderId}/complete",
    operation_id="CompleteOrder",
    response_class=Response,
    responses={
        200: {"description": "Успешный ответ"},
        400: {"model": Error, "description": "Некорректные параметры запроса"},
        409: {"model": Error, "description": "Конфликт при завершении заказа"},
        500: {"model": Error, "description": "Внутренняя ошибка сервиса"},
    },
    tags=["CompleteOrder"],
    summary="Завершить заказ",
    response_model_by_alias=True,
)
async def complete_order(
    courierId: Annotated[UUID, Path(description="Идентификатор курьера")],
    orderId: Annotated[UUID, Path(description="Идентификатор заказа")],
) -> None:
    """Позволяет завершить заказ"""
    if not BaseCompleteOrderApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    await BaseCompleteOrderApi.subclasses[0]().complete_order(courierId, orderId)
