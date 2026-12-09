# coding: utf-8

import importlib
import pkgutil
from typing import Annotated

from fastapi import APIRouter, Body, HTTPException

from .. import impl
from ..model.create_courier_response import CreateCourierResponse
from ..model.error import Error
from ..model.new_courier import NewCourier
from .create_courier_api_base import BaseCreateCourierApi

router = APIRouter()

for module in pkgutil.iter_modules(impl.__path__, impl.__name__ + "."):
    importlib.import_module(module.name)


@router.post(
    "/api/v1/couriers",
    operation_id="CreateCourier",
    status_code=201,
    responses={
        201: {"model": CreateCourierResponse, "description": "Курьер успешно создан"},
        400: {"model": Error, "description": "Некорректные параметры запроса"},
        409: {"model": Error, "description": "Конфликт при создании курьера"},
        500: {"model": Error, "description": "Внутренняя ошибка сервиса"},
    },
    tags=["CreateCourier"],
    summary="Добавить курьера",
    response_model_by_alias=True,
)
async def create_courier(
    new_courier: Annotated[NewCourier, Body(description="Курьер")],
) -> CreateCourierResponse:
    """Позволяет добавить курьера"""
    if not BaseCreateCourierApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseCreateCourierApi.subclasses[0]().create_courier(new_courier)
