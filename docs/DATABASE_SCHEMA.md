# Database Schema - OceanWatch AI

## ER Diagram
```mermaid
erDiagram
  ResearchOrganization ||--o{ User : has
  ResearchOrganization ||--o{ MarineObservation : owns
  ResearchOrganization ||--o{ ConservationProject : leads
  User ||--o{ MarineObservation : creates
  User ||--o{ AIClassificationResult : runs
  MarineObservation ||--o{ SpeciesObservation : links
  Species ||--o{ SpeciesObservation : identifies
  MarineObservation ||--o{ AIClassificationResult : analyzed
  PollutionIncident ||--o{ DebrisDetection : has
  User ||--o{ PollutionIncident : reports
  MonitoringSensor ||--o{ WaterQualityReading : produces
  MonitoringSensor ||--o{ SensorEvent : emits
  MarineObservation ||--o{ WaterQualityReading : context
  MarineHabitat ||--o{ HabitatAssessment : assessed
  ConservationProject ||--o{ FieldSurvey : includes
  ConservationProject ||--o{ ResearchDocument : stores
  User ||--o{ AuditLog : acts

  User {int id string email string role int organization_id}
  MarineObservation {int id string observation_type float latitude float longitude datetime observed_at string verification_status bool is_sample}
  Species {int id string scientific_name string common_name string category}
  SpeciesObservation {int id int observation_id int species_id float confidence string verification_status}
  AIClassificationResult {int id string task_type string model_name json predictions string verification_status}
  PollutionIncident {int id string incident_type string severity string status float latitude float longitude bool is_sample}
  DebrisDetection {int id int incident_id json detections int detection_count string verification_status}
  MonitoringSensor {int id string name string sensor_type string status float latitude float longitude}
  WaterQualityReading {int id int sensor_id datetime recorded_at float temperature_c float ph float dissolved_oxygen_mg_l float salinity_psu float turbidity_ntu}
  MarineHabitat {int id string name string habitat_type json boundary_geojson string condition}
  ConservationProject {int id string name string status}
  EnvironmentalAlert {int id string alert_type string severity string status string reason}
  AuditLog {int id int user_id string action string resource_type string resource_id}
```

## Tables
- `users`, `research_organizations` (RBAC & tenancy)
- `marine_observations` (core observation + lat/lon + GeoJSON point)
- `species`, `species_observations`, `ai_classification_results` (catalog + unverified/verified links)
- `pollution_incidents`, `debris_detections`
- `monitoring_sensors`, `sensor_events`, `water_quality_readings`
- `marine_habitats`, `habitat_assessments`
- `conservation_projects`, `field_surveys`, `research_documents`
- `environmental_alerts`, `audit_logs`

## Spatial/time-series notes
- PostGIS: use `GEOGRAPHY(POINT,4326)` / `GEOMETRY(POLYGON,4326)` columns and GIST indexes in production; this code stores lat/lon + GeoJSON portably and can be migrated to native PostGIS columns.
- TimescaleDB: convert `water_quality_readings` to a hypertable partitioned by `recorded_at` for scale.
