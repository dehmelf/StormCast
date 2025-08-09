import json
import logging
from typing import Any, AsyncIterator, Callable, Optional

from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

logger = logging.getLogger(__name__)


def json_serializer(value: Any) -> bytes:
    return json.dumps(value, separators=(",", ":"), default=str).encode("utf-8")


def json_deserializer(value: bytes) -> Any:
    return json.loads(value.decode("utf-8"))


async def create_producer(bootstrap_servers: str) -> AIOKafkaProducer:
    producer = AIOKafkaProducer(bootstrap_servers=bootstrap_servers, value_serializer=json_serializer)
    await producer.start()
    return producer


async def create_consumer(
    bootstrap_servers: str,
    topic: str,
    group_id: str,
    auto_offset_reset: str = "latest",
) -> AIOKafkaConsumer:
    consumer = AIOKafkaConsumer(
        topic,
        bootstrap_servers=bootstrap_servers,
        group_id=group_id,
        enable_auto_commit=True,
        auto_offset_reset=auto_offset_reset,
        value_deserializer=json_deserializer,
    )
    await consumer.start()
    return consumer


async def iterate_consumer(consumer: AIOKafkaConsumer) -> AsyncIterator[Any]:
    try:
        async for msg in consumer:
            yield msg
    finally:
        await consumer.stop() 