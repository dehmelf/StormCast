import argparse
import asyncio
import logging
from datetime import datetime, timezone
from typing import Optional

from libs.common.settings import settings
from libs.common.kafka import create_producer

logger = logging.getLogger("process-raster")


def compute_cloud_smoke_stub() -> tuple[float, float]:
    # TODO: replace with rasterio/xarray computation per spec §7
    return 0.3, 0.6


async def process_scene(scene_id: str) -> None:
    cloud_frac, smoke_score = compute_cloud_smoke_stub()
    s3_url = f"s3://{settings.s3_bucket_proc}/{scene_id}/composite_cog.tif"

    producer = await create_producer(settings.kafka_broker)
    try:
        payload = {
            "scene_id": scene_id,
            "bandset": [2, 13, 14],
            "cloud_frac": cloud_frac,
            "smoke_score": smoke_score,
            "s3": s3_url,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        await producer.send_and_wait("tiles.processed", value=payload)
        logger.info("emitted tiles.processed scene=%s", scene_id)
    finally:
        await producer.stop()


async def main(scene_id: Optional[str]) -> None:
    logging.basicConfig(level=logging.INFO)
    if scene_id:
        await process_scene(scene_id)
    else:
        logger.info("Waiting for scenes... (stub)")
        # TODO: subscribe to tiles.new, aggregate bands, process per scene
        while True:
            await asyncio.sleep(60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene-id")
    args = parser.parse_args()
    asyncio.run(main(args.scene_id)) 