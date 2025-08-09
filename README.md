# EO-Weather: Earth Observation & Weather Streaming Platform (GOES + Stations → Smoke/Severe Alerts)

This repo contains a distributed pipeline that ingests GOES ABI tiles and weather-station updates, computes cloud/smoke features, fuses with surface weather, and serves real-time alerts with a replayable map UI.

## Services
- ingest-goes
- ingest-stations
- process-raster
- fuse-features
- alert-engine
- api-gateway
- web-ui

## Infra
- Redpanda (Kafka API)
- Postgres + PostGIS
- MinIO (S3-compatible)
- Prometheus + Grafana

## Quickstart

1) Create env file

```bash
cp .env.example .env
# edit .env to set keys like OWM_API_KEY
```

2) Start infra

```bash
docker compose -f infra/docker-compose.yml --env-file .env up -d
```

3) Seed an AOI (Bay Area example)

```bash
python tools/seed_aoi.py --name bayarea --bbox -124.5,32.2,-113.5,42.5
```

4) Run services locally (new terminals)

```bash
uvicorn services.api_gateway.main:app --reload --port 8000
python -m services.ingest_goes --aoi bayarea --dry-run
python -m services.process_raster
python -m services.ingest_stations
python -m services.fuse_features
python -m services.alert_engine
```

5) Open UI

- Web UI dev server: run `npm install && npm run dev` in `web-ui` (or serve static build later)

## Routes (API Gateway)
- GET /health
- GET /aoi; POST /aoi
- GET /tiles/{z}/{x}/{y}.png
- GET /features?aoi_id&from&to
- GET /alerts?aoi_id&from&to

## Topics (Kafka/Redpanda)
- tiles.new
- tiles.processed
- stations.update
- features.fused
- alerts.fired

## Data Model (DB)
- aois(id, name, geom)
- tiles(scene_id, ts, bbox, s3_raw, s3_proc)
- stations(station_id, geom, provider)
- features(id, aoi_id, ts, cloud_frac, smoke_score, wind_ms, rh, nowcast_smoke)
- alerts(id, aoi_id, ts, type, score, payload)

## Development Notes
- Python version: 3.11+
- Install dependencies: `pip install -r requirements.txt`
- Lint/format: `ruff`, `black` (optional)
- Observability: Prometheus metrics exported by services, Grafana dashboards in `infra/grafana/`

## Roadmap
See spec in issue tracker and `README` for milestones. 