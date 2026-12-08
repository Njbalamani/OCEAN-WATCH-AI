# Geospatial Architecture - OceanWatch AI

## Storage
- Each spatial record stores `latitude`/`longitude` and a GeoJSON point (`location_geojson`).
- Habitats store `boundary_geojson` (Polygon/MultiPolygon).
- Production: use PostGIS native geometry columns + GIST indexes:
  - `location GEOGRAPHY(POINT,4326)` on observations/incidents/sensors
  - `boundary GEOMETRY(POLYGON,4326)` on habitats

## APIs
- `GET /api/v1/geo/observations?min_lon&min_lat&max_lon&max_lat&observation_type=` -> GeoJSON FeatureCollection (bbox filter)
- `GET /api/v1/geo/incidents` -> FeatureCollection
- `GET /api/v1/geo/sensors` -> FeatureCollection
- `GET /api/v1/geo/habitats` -> FeatureCollection (polygon geometries)

## Frontend map
- MapLibre GL JS renders layers (circle for points, fill/line for habitat polygons).
- Popups show record properties; sample records are labeled.

## Spatial indexing (PostGIS)
```sql
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE INDEX idx_observations_loc ON marine_observations USING GIST ((ST_SetSRID(ST_MakePoint(longitude, latitude),4326)));
CREATE INDEX idx_incidents_loc ON pollution_incidents USING GIST ((ST_SetSRID(ST_MakePoint(longitude, latitude),4326)));
```

## Example spatial query
```sql
-- observations within a bbox
SELECT id, title FROM marine_observations
WHERE latitude BETWEEN :min_lat AND :max_lat
  AND longitude BETWEEN :min_lon AND :max_lon;
```
