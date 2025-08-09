import asyncio
import argparse
import logging
from datetime import datetime, timezone
import uuid

from libs.common.settings import settings
from libs.common.kafka import create_producer
from libs.geo.utils import bbox_tuple

logger = logging.getLogger("ingest-goes")


async def publish_dummy(aoi: str) -> None:
    producer = await create_producer(settings.kafka_broker)
    try:
        lon_min, lat_min, lon_max, lat_max = bbox_tuple(settings.aoi_bbox)
        scene_id = f"dummy_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
        for band in (2, 13, 14):
            payload = {
                "key": scene_id,
                "bucket": settings.goes_aws_bucket,
                "key_cog": f"{scene_id}_B{band}.tif",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "band": band,
                "geo": {"bbox": [lon_min, lat_min, lon_max, lat_max]},
            }
            await producer.send_and_wait("tiles.new", value=payload)
            logger.info("published tiles.new band=%s scene=%s", band, scene_id)
    finally:
        await producer.stop()


async def main(aoi: str, dry_run: bool, interval: int) -> None:
    logging.basicConfig(level=logging.INFO)
    while True:
        if dry_run:
            await publish_dummy(aoi)
        # TODO: implement real GOES discovery via AWS Open Data listings
        await asyncio.sleep(interval)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--aoi", default="bayarea")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--interval", type=int, default=300)
    args = parser.parse_args()

    asyncio.run(main(args.aoi, args.dry_run, args.interval)) 