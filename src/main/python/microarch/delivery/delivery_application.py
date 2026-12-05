from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from functools import partial

import uvicorn
from fastapi import FastAPI
from sqlalchemy.orm import sessionmaker

from .adapters.out.postgres.database import create_postgres_engine
from .adapters.out.postgres.unit_of_work import open_unit_of_work
from .application_properties import ApplicationProperties, load_configuration
from .config.jackson_config import ApplicationJSONResponse
from .core.application.dispatch_order_handler import DispatchOrderHandler
from .core.domain.services.order_dispatch_service import OrderDispatchService
from .global_exception_handler import GlobalExceptionHandler

configuration = load_configuration()
properties = ApplicationProperties.load(configuration)
engine = create_postgres_engine(configuration["database"])
session_factory = sessionmaker(engine)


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
app.state.dispatch_order = DispatchOrderHandler(
    partial(open_unit_of_work, session_factory), OrderDispatchService()
)


def main() -> None:
    uvicorn.run(app, host="0.0.0.0", port=int(configuration["server"]["port"]))


if __name__ == "__main__":
    main()
