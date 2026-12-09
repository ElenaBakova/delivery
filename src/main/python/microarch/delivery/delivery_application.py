from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from sqlalchemy.orm import sessionmaker

from .adapters.out.postgres.database import create_postgres_engine
from .application_properties import ApplicationProperties, load_configuration
from .config.jackson_config import ApplicationJSONResponse
from .global_exception_handler import GlobalExceptionHandler
from .handler_factory import HandlerFactory

configuration = load_configuration()
properties = ApplicationProperties.load(configuration)
engine = create_postgres_engine(configuration["database"])
session_factory = sessionmaker(engine)
handler_factory = HandlerFactory(session_factory)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    try:
        yield
    finally:
        engine.dispose()


app = FastAPI(
    title=configuration["application"]["name"],
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    default_response_class=ApplicationJSONResponse,
    exception_handlers={Exception: GlobalExceptionHandler().handle_unexpected},
    lifespan=lifespan,
)
app.state.properties = properties
app.state.dispatch_order = handler_factory.dispatch_order()
app.state.assign_order_to_courier = handler_factory.assign_order_to_courier()
app.state.complete_order = handler_factory.complete_order()
app.state.create_courier = handler_factory.create_courier()
app.state.create_order = handler_factory.create_order()
app.state.move_courier = handler_factory.move_courier()
app.state.get_all_couriers = handler_factory.get_all_couriers()
app.state.get_not_completed_orders = handler_factory.get_not_completed_orders()


def main() -> None:
    uvicorn.run(app, host="0.0.0.0", port=int(configuration["server"]["port"]))


if __name__ == "__main__":
    main()
