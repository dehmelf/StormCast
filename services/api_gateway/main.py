from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from datetime import datetime
import io
import boto3
import os

from libs.common.settings import settings
from libs.common.db import create_engine, fetch_all, execute
from libs.geo.utils import bbox_to_geom, geom_to_wkt

app = FastAPI(title="EO-Weather API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = create_engine(settings.database_url)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.get("/aoi")
async def list_aoi() -> List[dict]:
    rows = await fetch_all(engine, "SELECT id, name, ST_AsGeoJSON(geom) FROM aois ORDER BY id")
    return [{"id": r[0], "name": r[1], "geom": r[2]} for r in rows]


@app.post("/aoi")
async def create_aoi(name: str = Query(...), bbox: str = Query(...)) -> dict:
    geom = bbox_to_geom(bbox)
    aoi_id = name.lower().replace(" ", "")
    sql = "INSERT INTO aois (id, name, geom) VALUES (:id, :name, ST_GeomFromText(:wkt, 4326)) ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name, geom=EXCLUDED.geom"
    await execute(engine, sql, {"id": aoi_id, "name": name, "wkt": geom_to_wkt(geom)})
    return {"id": aoi_id, "name": name}


@app.get("/tiles/{z}/{x}/{y}.png")
async def get_tile(z: int, x: int, y: int) -> Response:
    key = f"tiles/{z}/{x}/{y}.png"
    s3 = boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
    )
    try:
        obj = s3.get_object(Bucket=settings.s3_bucket_proc, Key=key)
        data: bytes = obj["Body"].read()
        return Response(content=data, media_type="image/png")
    except Exception:
        raise HTTPException(status_code=404, detail="Tile not found")


@app.get("/features")
async def get_features(aoi_id: str, from_: str = Query(alias="from"), to: str = Query(...)) -> List[dict]:
    sql = (
        "SELECT ts, cloud_frac, smoke_score, wind_ms, rh, nowcast_smoke "
        "FROM features WHERE aoi_id = :aoi_id AND ts >= :from_ts AND ts <= :to_ts "
        "ORDER BY ts"
    )
    rows = await fetch_all(engine, sql, {"aoi_id": aoi_id, "from_ts": from_, "to_ts": to})
    return [
        {
            "ts": r[0].isoformat() if hasattr(r[0], "isoformat") else r[0],
            "cloud_frac": r[1],
            "smoke_score": r[2],
            "wind_ms": r[3],
            "rh": r[4],
            "nowcast_smoke": r[5],
        }
        for r in rows
    ]


@app.get("/alerts")
async def get_alerts(aoi_id: str, from_: str = Query(alias="from"), to: str = Query(...)) -> List[dict]:
    sql = (
        "SELECT ts, type, score, payload FROM alerts "
        "WHERE aoi_id = :aoi_id AND ts >= :from_ts AND ts <= :to_ts ORDER BY ts"
    )
    rows = await fetch_all(engine, sql, {"aoi_id": aoi_id, "from_ts": from_, "to_ts": to})
    return [
        {
            "ts": r[0].isoformat() if hasattr(r[0], "isoformat") else r[0],
            "type": r[1],
            "score": r[2],
            "payload": r[3],
        }
        for r in rows
    ] 