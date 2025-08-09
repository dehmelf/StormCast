import argparse
from libs.common.settings import settings
from libs.common.db import create_engine, execute
from libs.geo.utils import bbox_to_geom, geom_to_wkt


async def seed(name: str, bbox: str) -> None:
    engine = create_engine(settings.database_url)
    aoi_id = name.lower().replace(" ", "")
    geom = bbox_to_geom(bbox)
    sql = "INSERT INTO aois (id, name, geom) VALUES (:id, :name, ST_GeomFromText(:wkt, 4326)) ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name, geom=EXCLUDED.geom"
    await execute(engine, sql, {"id": aoi_id, "name": name, "wkt": geom_to_wkt(geom)})
    print(f"Seeded AOI {aoi_id}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--bbox", required=True)
    args = parser.parse_args()
    import asyncio

    asyncio.run(seed(args.name, args.bbox)) 