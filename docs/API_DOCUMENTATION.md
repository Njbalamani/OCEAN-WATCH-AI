# API Documentation - OceanWatch AI

Base URL: `/api/v1` (Swagger UI: `/docs`)

## Auth
- `POST /auth/login` ? body `{email,password}` -> JWT
- `POST /auth/register` ? admin only
- `GET /auth/me`

## Observations
- `GET /observations?observation_type=&verification_status=`
- `POST /observations` (admin/scientist/analyst)
- `POST /observations/upload-image` (multipart)
- `GET /observations/{id}`
- `PATCH /observations/{id}/verify?status=verified|pending_review|rejected|unverified` (admin/scientist)

## Species
- `GET /species?q=`
- `POST /species`
- `POST /species/identify` (multipart `file`, optional `observation_id`) -> unverified candidates + stored record
- `GET /species/classifications`
- `PATCH /species/classifications/{id}/verify?status=...&species_id=`
- `GET/POST /species/observations`

## Pollution & Debris
- `GET/POST /pollution/incidents`
- `PATCH /pollution/incidents/{id}`
- `POST /pollution/detect` (multipart) -> heuristic debris candidates (unverified)
- `GET /pollution/detections`
- `PATCH /pollution/detections/{id}/verify`

## Water Quality & Sensors
- `GET/POST /water-quality`
- `POST /water-quality/ingest` (authenticated service account)
- `GET/POST/PATCH /sensors`
- `GET/POST /sensors/events`

## Habitats & Projects
- `GET/POST /habitats`, `GET/POST /habitats/assessments`
- `GET/POST/PATCH /projects`, `GET/POST /projects/surveys`

## Alerts, Geo, Analytics, Admin
- `GET /alerts`, `PATCH /alerts/{id}`
- `GET /geo/observations?bbox=...`, `/geo/incidents`, `/geo/habitats`, `/geo/sensors` (GeoJSON FeatureCollections)
- `GET /analytics/summary`, `/analytics/observations-by-type`, `/analytics/pollution-by-severity`, `/analytics/water-quality-trends`
- `GET/POST /admin/organizations`, `GET /admin/audit-logs`
- `GET/POST /documents`
