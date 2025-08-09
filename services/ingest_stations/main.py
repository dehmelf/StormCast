import asyncio
import logging
import os
from datetime import datetime, timezone
from typing import Any

import aiohttp

from libs.common.settings import settings
from libs.common.kafka import create_producer
from libs.common.db import create_engine, execute

logger = logging.getLogger("ingest-stations")


OWM_URL = "https://api.openweathermap.org/data/2.5/weather"


async def upsert_station(engine, station_id: str, lat: float, lon: float, provider: str = "OWM") -> None:
    sql = (
        "INSERT INTO stations (station_id, geom, provider) "
        "VALUES (:sid, ST_SetSRID(ST_MakePoint(:lon, :lat), 4326), :prov) "
        "ON CONFLICT (station_id) DO UPDATE SET geom = EXCLUDED.geom, provider = EXCLUDED.provider"
    )
    await execute(engine, sql, {"sid": station_id, "lon": lon, "lat": lat, "prov": provider})


async def poll_and_publish(interval: int) -> None:
    logging.basicConfig(level=logging.INFO)
    if not settings.owm_api_key:
        logger.warning("OWM_API_KEY not set; stations ingestion disabled")
        return

    engine = create_engine(settings.database_url)
    producer = await create_producer(settings.kafka_broker)

    # For MVP, query a few known stations by city IDs around AOI (simplified)
    sample_cities = [5391959, 5391997, 5392171]  # SF, San Jose, Santa Rosa (example IDs)

    async with aiohttp.ClientSession() as session:
        try:
            while True:
                for city_id in sample_cities:
                    params = {"id": city_id, "appid": settings.owm_api_key, "units": "metric"}
                    try:
                        async with session.get(OWM_URL, params=params, timeout=20) as resp:
                            if resp.status == 429:
                                logger.warning("OWM rate limited; backing off")
                                await asyncio.sleep(60)
                                continue
                            resp.raise_for_status()
                            data: dict[str, Any] = await resp.json()
                            lat = float(data["coord"]["lat"])  # type: ignore[index]
                            lon = float(data["coord"]["lon"])  # type: ignore[index]
                            wind = data.get("wind", {})
                            main = data.get("main", {})
                            gust = float(wind.get("gust", wind.get("speed", 0)))
                            payload = {
                                "station_id": str(city_id),
                                "ts": datetime.now(timezone.utc).isoformat(),
                                "lat": lat,
                                "lon": lon,
                                "temp_c": float(main.get("temp", 0)),
                                "rh": float(main.get("humidity", 0)),
                                "wind_ms": float(wind.get("speed", 0)),
                                "wind_dir": float(wind.get("deg", 0)),
                                "gust_ms": float(gust),
                                "pm25": None,
                            }
                            await producer.send_and_wait("stations.update", value=payload)
                            await upsert_station(engine, payload["station_id"], lat, lon)
                            logger.info("published stations.update station=%s", payload["station_id"])
                    except Exception as e:
                        logger.exception("OWM fetch failed: %s", e)
                        await asyncio.sleep(5)
                await asyncio.sleep(interval)
        finally:
            await producer.stop()


if __name__ == "__main__":
    asyncio.run(poll_and_publish(interval=180)) 