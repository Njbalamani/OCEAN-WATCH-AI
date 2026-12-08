# System Architecture - OceanWatch AI

## Overview
OceanWatch AI is a full-stack marine intelligence platform:
- **Frontend**: React + TypeScript + Vite + Tailwind + MapLibre + Recharts.
- **Backend**: FastAPI (Python) with JWT auth, RBAC, audit logging, rate limiting.
- **DB**: PostgreSQL + PostGIS for spatial data; JSON/relational storage for records. (Dev/tests can use SQLite.)
- **AI**: PyTorch MobileNetV3 (when weights available) for image classification candidates; OpenCV heuristic pipeline for debris candidate detection.
- **Storage**: Local upload store (configurable) for images/documents.

## Component diagram
```mermaid
flowchart LR
  U[User Browser\nReact Dashboard] -->|HTTPS/JSON + JWT| API[FastAPI /api/v1]
  API --> AUTH[Auth/RBAC]
  API --> OBS[Observations & Species]
  API --> POLL[Pollution & Debris]
  API --> WQ[Water Quality & Sensors]
  API --> GEO[Geo APIs]
  API --> ANA[Analytics & Alerts]
  API --> AUD[Audit Log]
  OBS --> DB[(PostgreSQL + PostGIS)]
  POLL --> DB
  WQ --> DB
  GEO --> DB
  ANA --> DB
  AUD --> DB
  OBS --> AI1[Species Classifier\nPyTorch MobileNetV3]
  POLL --> AI2[Debris Detector\nOpenCV heuristic / YOLO-ready]
  API --> FS[(Upload Storage)]
  SENS[Sensor Gateway / Manual Entry] -->|Authenticated ingest API| WQ
```

## Data flow
```mermaid
sequenceDiagram
  participant User
  participant UI as React UI
  participant API as FastAPI
  participant AI as AI Pipeline
  participant DB as PostgreSQL/PostGIS

  User->>UI: Upload marine image
  UI->>API: POST /species/identify (JWT, multipart)
  API->>API: Validate + store image
  API->>AI: preprocess + classify
  AI-->>API: candidates + confidences (or model_unavailable)
  API->>DB: save AIClassificationResult (unverified)
  API-->>UI: result + record_id (UNVERIFIED)
  User->>UI: Expert verifies
  UI->>API: PATCH /species/classifications/{id}/verify
  API->>DB: update status + create verified SpeciesObservation
```

## Key design decisions
- **Integrity-first**: AI outputs are never auto-confirmed; verification status is explicit.
- **Portable geo**: lat/lon columns + GeoJSON fields; PostGIS recommended in production (spatial indexes/queries).
- **Alert reasons**: every alert stores a human-readable reason referencing the source record and rule.
- **Security**: JWT, RBAC, rate limiting, upload type/size validation, audit log.
