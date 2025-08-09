CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS aois (
  id text PRIMARY KEY,
  name text NOT NULL,
  geom geometry(POLYGON, 4326) NOT NULL
);

CREATE TABLE IF NOT EXISTS tiles (
  scene_id text PRIMARY KEY,
  ts timestamptz NOT NULL,
  bbox geometry(POLYGON, 4326) NOT NULL,
  s3_raw text,
  s3_proc text
);

CREATE TABLE IF NOT EXISTS stations (
  station_id text PRIMARY KEY,
  geom geometry(POINT, 4326) NOT NULL,
  provider text
);

CREATE TABLE IF NOT EXISTS features (
  id bigserial PRIMARY KEY,
  aoi_id text REFERENCES aois(id),
  ts timestamptz NOT NULL,
  cloud_frac real,
  smoke_score real,
  wind_ms real,
  rh real,
  nowcast_smoke real
);

CREATE TABLE IF NOT EXISTS alerts (
  id bigserial PRIMARY KEY,
  aoi_id text REFERENCES aois(id),
  ts timestamptz NOT NULL,
  type text,
  score real,
  payload jsonb
); 