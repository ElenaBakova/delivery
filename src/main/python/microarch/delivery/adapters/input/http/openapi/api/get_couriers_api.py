# coding: utf-8

import importlib
import pkgutil

from fastapi import APIRouter, HTTPException

from .. import impl
from ..model.courier import Courier
from ..model.error import Error
from .get_couriers_api_base import BaseGetCouriersApi

router = APIRouter()

for module in pkgutil.iter_modules(impl.__path__, impl.__name__ + "."):
    importlib.import_module(module.name)


@router.get(
    "/api/v1/couriers",
    operation_id="GetCouriers",
    responses={
        200: {"model": list[Courier], "description": "Успешный ответ"},
        400: {"model": Error, "description": "Некорректные параметры запроса"},
        500: {"model": Error, "description": "Внутренняя ошибка сервиса"},
    },
    tags=["GetCouriers"],
    summary="Получить всех курьеров",
    response_model_by_alias=True,
)
async def get_couriers() -> list[Courier]:
    """Позволяет получить всех курьеров"""
    if not BaseGetCouriersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseGetCouriersApi.subclasses[0]().get_couriers()
