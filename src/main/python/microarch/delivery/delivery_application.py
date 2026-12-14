from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import Depends, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from grpc import aio
from sqlalchemy.ext.asyncio import async_sessionmaker

from .adapters.input.http.openapi.api import (
    complete_order_api,
    create_courier_api,
    create_order_api,
    get_couriers_api,
    get_orders_api,
    move_courier_api,
)
from .adapters.input.http.openapi.impl.controllers import bind_controller_use_cases
from .adapters.input.kafka.kafka_consumer import BasketEventsConsumer
from .adapters.out.grpc.geo_client_impl import GeoClientImpl
from .adapters.out.postgres.database import create_postgres_engine
from .application_properties import ApplicationProperties, load_configuration
from .config.jackson_config import ApplicationJSONResponse
from .global_exception_handler import GlobalExceptionHandler
from .handler_factory import HandlerFactory

configuration = load_configuration()
properties = ApplicationProperties.load(configuration)
engine = create_postgres_engine(configuration["database"])
session_factory = async_sessionmaker(engine, expire_on_commit=False)
handler_factory = HandlerFactory(session_factory)
exception_handler = GlobalExceptionHandler()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    geo = properties.grpc.geo_service
    try:
        async with aio.insecure_channel(f"{geo.host}:{geo.port}") as channel:
            create_order = handler_factory.create_order(GeoClientImpl(channel))
            app.state.create_order = create_order

            async with BasketEventsConsumer(create_order).running(properties.kafka):
            scheduler = AsyncIOScheduler()
            scheduler.add_job(
                app.state.dispatch_order.handle,
                "interval",
                seconds=1,
                max_instances=1,
            )
            scheduler.start()
            try:
                yield
            finally:
                scheduler.shutdown(wait=True)
    finally:
        await engine.dispose()


app = FastAPI(
    title=configuration["application"]["name"],
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    default_response_class=ApplicationJSONResponse,
    exception_handlers={
        Exception: exception_handler.handle,
        HTTPException: exception_handler.handle,
        RequestValidationError: exception_handler.handle,
    },
    lifespan=lifespan,
)
app.state.properties = properties
app.state.dispatch_order = handler_factory.dispatch_order()
app.state.assign_order_to_courier = handler_factory.assign_order_to_courier()
app.state.complete_order = handler_factory.complete_order()
app.state.create_courier = handler_factory.create_courier()
app.state.move_courier = handler_factory.move_courier()
app.state.get_all_couriers = handler_factory.get_all_couriers()
app.state.get_not_completed_orders = handler_factory.get_not_completed_orders()

for api in (
    complete_order_api,
    create_courier_api,
    create_order_api,
    get_couriers_api,
    get_orders_api,
    move_courier_api,
):
    app.include_router(api.router, dependencies=[Depends(bind_controller_use_cases)])


def main() -> None:
    uvicorn.run(app, host="0.0.0.0", port=int(configuration["server"]["port"]))


if __name__ == "__main__":
    main()
