from pydantic import BaseModel, Field
from typing import List, Optional


class TilesNew(BaseModel):
    key: str
    bucket: str
    key_cog: str
    timestamp: str
    band: int
    geo: dict


class TilesProcessed(BaseModel):
    scene_id: str
    bandset: List[int]
    cloud_frac: float
    smoke_score: float
    s3: str
    timestamp: str


class StationUpdate(BaseModel):
    station_id: str
    ts: str
    lat: float
    lon: float
    temp_c: float
    rh: float
    wind_ms: float
    wind_dir: float
    gust_ms: float
    pm25: Optional[float] = Field(default=None)


class FeaturesFused(BaseModel):
    aoi_id: str
    ts: str
    cloud_frac: float
    smoke_score: float
    wind_ms: float
    rh: float
    nowcast_smoke: float


class AlertFired(BaseModel):
    aoi_id: str
    ts: str
    type: str
    score: float
    rules: list[str] 