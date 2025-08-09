from __future__ import annotations
from shapely.geometry import box, mapping, shape
from shapely.geometry.base import BaseGeometry
from typing import Tuple


def bbox_to_geom(bbox_str: str) -> BaseGeometry:
    lon_min, lat_min, lon_max, lat_max = [float(x) for x in bbox_str.split(",")]
    return box(lon_min, lat_min, lon_max, lat_max)


def geom_to_wkt(geom: BaseGeometry) -> str:
    return geom.wkt


def geom_to_geojson(geom: BaseGeometry) -> dict:
    return mapping(geom)


def bbox_tuple(bbox_str: str) -> Tuple[float, float, float, float]:
    lon_min, lat_min, lon_max, lat_max = [float(x) for x in bbox_str.split(",")]
    return lon_min, lat_min, lon_max, lat_max 