# Marine Data Pipeline - OceanWatch AI

```mermaid
flowchart TD
  A[Field Observer / Analyst] -->|manual entry| B[Observations API]
  C[Sensor Gateway / Service Account] -->|authenticated ingest| D[Water Quality Ingest API]
  E[Image Upload] --> F[Validation: type/size]
  F --> G[Storage]
  G --> H{Task}
  H -->|species| I[Preprocess + Classifier]
  H -->|debris| J[Preprocess + Debris Detector]
  I --> K[AIClassificationResult (unverified)]
  J --> L[DebrisDetection (unverified)]
  B --> M[(DB)]
  D --> M
  K --> M
  L --> M
  D --> N[Threshold Evaluator]
  N --> O[EnvironmentalAlert with reason]
  O --> M
  M --> P[Analytics/Geo/Dashboard]
```

## Ingestion rules
- Manual observation/water-quality entry: authenticated user, validated ranges/types.
- Sensor ingest: authenticated endpoint (`/water-quality/ingest`) for a service account; no unauthenticated public writes.
- Images: MIME allowlist, size limit, stored with random names.

## Threshold alerts (configurable in code/constants)
- Temperature: [-2, 35] ?C, pH: [7.5, 8.5], DO: [4, 14] mg/L, Salinity: [10, 40] PSU, Turbidity: [0, 50] NTU.
- Out-of-range generates an alert with the measured value, range, source reading id, and timestamp.
