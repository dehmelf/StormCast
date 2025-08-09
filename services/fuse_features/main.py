import asyncio
import logging
from datetime import datetime, timezone
from typing import Any

from libs.common.settings import settings
from libs.common.kafka import create_consumer, create_producer
from libs.common.db import create_engine, fetch_all

logger = logging.getLogger("fuse-features")


async def compute_station_stats(engine) -> tuple[float, float, float]:
    # Compute mean wind and RH over last 10 minutes (stub: fixed values)
    # Replace with query to recent station updates table if persisted
    wind_ms = 8.0
    rh = 42.0
    gust_ms = 10.0
    return wind_ms, rh, gust_ms


async def run() -> None:
    logging.basicConfig(level=logging.INFO)
    engine = create_engine(settings.database_url)
    consumer = await create_consumer(settings.kafka_broker, "tiles.processed", group_id="fuse-features")
    producer = await create_producer(settings.kafka_broker)

    try:
        async for msg in consumer:
            tile: dict[str, Any] = msg.value
            wind_ms, rh, gust_ms = await compute_station_stats(engine)
            now = datetime.now(timezone.utc).isoformat()
            fused = {
                "aoi_id": "bayarea",
                "ts": tile.get("timestamp", now),
                "cloud_frac": float(tile["cloud_frac"]),
                "smoke_score": float(tile["smoke_score"]),
                "wind_ms": wind_ms,
                "rh": rh,
                "nowcast_smoke": max(float(tile["smoke_score"]), 0.6 * float(tile["smoke_score"]))
            }
            await producer.send_and_wait("features.fused", value=fused)
            logger.info("emitted features.fused ts=%s", fused["ts"])
    finally:
        await producer.stop()
        await consumer.stop()


if __name__ == "__main__":
    asyncio.run(run()) 