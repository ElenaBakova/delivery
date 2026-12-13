from grpc import StatusCode, aio
from libs.errs import Error, Result
from microarch.delivery.contracts.geo_pb2 import (
    GetGeolocationReply,
    GetGeolocationRequest,
)
from microarch.delivery.contracts.geo_pb2_grpc import GeoStub
from microarch.delivery.core.domain.model.location.location import Location
from microarch.delivery.core.ports.geo_client import GeoClient


# Pass street to grpc, get Location(x, y)
class GeoClientImpl(GeoClient):
    def __init__(self, channel: aio.Channel, *, timeout: float = 10.0) -> None:
        self._stub = GeoStub(channel)
        self._timeout = timeout

    async def get_location(self, street: str) -> Result[Location, Error]:
        try:
            reply: GetGeolocationReply = await self._stub.GetGeolocation(
                GetGeolocationRequest(street=street), timeout=self._timeout
            )
        except aio.AioRpcError as error:
            status = error.code()
            if status == StatusCode.UNAVAILABLE:
                return Result.failure(Error.of("geo.unavailable", "Geo is unavailable."))
            if status == StatusCode.DEADLINE_EXCEEDED:
                return Result.failure(Error.of("geo.timeout", "Geo request timed out."))
            return Result.failure(
                Error.of("geo.rpc.failed", f"Geo request failed ({status.name}).")
            )

        if not reply.HasField("location"):
            return Result.failure(
                Error.of("geo.location.missing", "Geo returned no location.")
            )

        try:
            location = Location(x=reply.location.x, y=reply.location.y)
        except ValueError as error:
            return Result.failure(
                Error.of(
                    "geo.location.invalid", f"Geo returned invalid coordinates: {error}"
                )
            )
        return Result.success(location)
