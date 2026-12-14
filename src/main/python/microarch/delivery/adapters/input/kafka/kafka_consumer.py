import asyncio
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, suppress
from uuid import UUID

from aiokafka import AIOKafkaConsumer, TopicPartition
from aiokafka.errors import KafkaError
from libs.errs import Error, Result
from microarch.delivery.application_properties import ApplicationProperties
from microarch.delivery.contracts.basket_events_pb2 import (
    BasketConfirmedIntegrationEvent,
)
from microarch.delivery.core.application.commands.create_order_command import (
    CreateOrderCommand,
)
from microarch.delivery.core.application.commands.create_order_command_handler import (
    CreateOrderCommandHandler,
)

logger = logging.getLogger(__name__)


class BasketEventsConsumer:
    def __init__(self, handler: CreateOrderCommandHandler) -> None:
        self._handler = handler

    async def listen(self, message: bytes) -> Result[None, Error]:
        event = BasketConfirmedIntegrationEvent.FromString(message)
        address = event.address
        command = CreateOrderCommand(
            order_id=UUID(event.basket_id),
            country=address.country,
            city=address.city,
            street=address.street,
            house=address.house,
            apartment=address.apartment,
            volume=event.volume,
        )

        return await self._handler.handle(command)

    @asynccontextmanager
    async def running(self, settings: ApplicationProperties.Kafka) -> AsyncIterator[None]:
        task = asyncio.create_task(self._consume(settings))
        try:
            yield
        finally:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task

    async def _consume(self, settings: ApplicationProperties.Kafka) -> None:
        while True:
            consumer = AIOKafkaConsumer(
                settings.basket_events_topic,
                bootstrap_servers=settings.bootstrap_servers,
                group_id=settings.consumer_group,
                auto_offset_reset=settings.auto_offset_reset,
                enable_auto_commit=False,
            )
            try:
                try:
                    await consumer.start()
                    while True:
                        message = await consumer.getone()
                        partition = TopicPartition(message.topic, message.partition)
                        payload = message.value
                        try:
                            if not isinstance(payload, bytes):
                                raise TypeError("Basket event payload must be bytes")
                            result = await self.listen(payload)
                        except Exception as error:
                            failure = type(error).__name__
                        else:
                            if result.is_success or result.error.code == "order.already.exists":
                                await consumer.commit({partition: message.offset + 1})
                                continue
                            failure = result.error.code

                        logger.warning(
                            "Basket message at %s offset %s will retry: %s",
                            partition,
                            message.offset,
                            failure,
                        )
                        if partition in consumer.assignment():
                            consumer.seek(partition, message.offset)
                        await asyncio.sleep(1)
                finally:
                    await consumer.stop()
            except KafkaError as error:
                logger.warning("Basket Kafka consumer will retry: %s", type(error).__name__)
            await asyncio.sleep(1)
