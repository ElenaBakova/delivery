# coding: utf-8

import importlib
import pkgutil
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, HTTPException, Path, Response

from .. import impl
from ..model.error import Error
from ..model.location import Location
from .move_courier_api_base import BaseMoveCourierApi

router = APIRouter()

for module in pkgutil.iter_modules(impl.__path__, impl.__name__ + "."):
    importlib.import_module(module.name)


@router.post(
    "/api/v1/couriers/{courierId}/move",
    operation_id="MoveCourier",
    response_class=Response,
    responses={
        200: {"description": "Успешный ответ"},
        400: {"model": Error, "description": "Некорректные параметры запроса"},
        409: {"model": Error, "description": "Конфликт при перемещении курьера"},
        500: {"model": Error, "description": "Внутренняя ошибка сервиса"},
    },
    tags=["MoveCourier"],
    summary="Переместить курьера",
    response_model_by_alias=True,
)
async def move_courier(
    courierId: Annotated[UUID, Path(description="Идентификатор курьера")],
    location: Annotated[Location, Body(description="Местоположение")],
) -> None:
    """Позволяет переместить курьера"""
    if not BaseMoveCourierApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    await BaseMoveCourierApi.subclasses[0]().move_courier(courierId, location)
