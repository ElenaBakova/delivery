import os
import re
import sysconfig
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import yaml


def load_configuration() -> dict[str, Any]:
    path = Path(__file__).resolve().parents[3] / "resources" / "application.yml"
    if not path.is_file():
        path = Path(sysconfig.get_path("data")) / "share" / "delivery" / "application.yml"
    config: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError("Application configuration must be a mapping")

    def resolve(value: Any) -> Any:
        if isinstance(value, dict):
            mapping = cast(dict[str, Any], value)
            return {key.replace("-", "_"): resolve(item) for key, item in mapping.items()}
        if isinstance(value, str):
            return re.sub(
                r"\$\{([^:}]+):([^}]*)\}",
                lambda match: os.getenv(match[1], match[2]),
                value,
            )
        return value

    return cast(dict[str, Any], resolve(config))


@dataclass(frozen=True)
class ApplicationProperties:
    @dataclass(frozen=True)
    class Grpc:
        @dataclass
        class GeoService:
            host: str | None = None
            port: int = 0

        geo_service: "ApplicationProperties.Grpc.GeoService" = field(
            default_factory=lambda: ApplicationProperties.Grpc.GeoService()
        )

    @dataclass(frozen=True)
    class Kafka:
        bootstrap_servers: str = "localhost:9092"
        consumer_group: str = "delivery-group"
        auto_offset_reset: str = "earliest"
        basket_events_topic: str = "basket.events"

    grpc: Grpc = field(default_factory=Grpc)
    kafka: Kafka = field(default_factory=Kafka)

    @classmethod
    def load(cls, config: dict[str, Any] | None = None) -> "ApplicationProperties":
        if config is None:
            config = load_configuration()
        app = config.get("app", {})
        geo = app.get("grpc", {}).get("geo_service", {})
        kafka = config.get("kafka", {})
        app_kafka = app.get("kafka", {})
        return cls(
            grpc=cls.Grpc(
                geo_service=cls.Grpc.GeoService(
                    host=geo.get("host"),
                    port=int(geo.get("port", 0)),
                )
            ),
            kafka=cls.Kafka(
                bootstrap_servers=kafka.get(
                    "bootstrap_servers", cls.Kafka.bootstrap_servers
                ),
                consumer_group=kafka.get("consumer_group", cls.Kafka.consumer_group),
                auto_offset_reset=kafka.get("auto_offset_reset", cls.Kafka.auto_offset_reset),
                basket_events_topic=app_kafka.get(
                    "basket_events_topic", cls.Kafka.basket_events_topic
                ),
            ),
        )
