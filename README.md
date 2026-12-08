# 🌊 OceanWatch AI

> **AI-powered marine biodiversity, ocean pollution & conservation intelligence platform.**

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white" />
  <img alt="React" src="https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black" />
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white" />
  <img alt="Vite" src="https://img.shields.io/badge/Vite-6-646CFF?logo=vite&logoColor=white" />
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-15+-4169E1?logo=postgresql&logoColor=white" />
  <img alt="PostGIS" src="https://img.shields.io/badge/PostGIS-enabled-316192?logo=postgis&logoColor=white" />
  <img alt="PyTorch" src="https://img.shields.io/badge/PyTorch-2.5-EE4C2C?logo=pytorch&logoColor=white" />
  <img alt="License" src="https://img.shields.io/badge/License-MIT-22c55e" />
</p>

OceanWatch AI unifies marine observation records, species cataloguing, pollution incident response,
water-quality monitoring, habitat assessments and conservation projects into a single, geospatially-aware
platform. It is built **integrity-first**: AI outputs are stored as *unverified predictions* and only become
"verified" once a human expert confirms them.

---

## 📚 Table of Contents

**Overview**
- [✨ Key Features](#-key-features)

**Architecture**
- [🏗️ System Architecture](#-system-architecture)
- [🔄 Data Flow](#-data-flow)
- [🗄️ Database Schema](#-database-schema)

**Stack & Layout**
- [🧰 Tech Stack](#-tech-stack)
- [📁 Project Structure](#-project-structure)

**Getting Started**
- [✅ Prerequisites](#-prerequisites)
- [🚀 Installation](#-installation)
  - [1. Clone the repository](#1-clone-the-repository)
  - [2. Backend setup](#2-backend-setup)
  - [3. Frontend setup](#3-frontend-setup)
- [🔧 Environment Variables](#-environment-variables)

**Usage**
- [▶️ Running the Application](#-running-the-application)
  - [Backend](#backend)
  - [Frontend](#frontend)
  - [Production build](#production-build)
- [👤 Default Development Users](#-default-development-users)

**Reference**
- [🔌 API Reference](#-api-reference)
- [🧪 Testing](#-testing)
- [🤖 AI Models & Data Integrity](#-ai-models--data-integrity)
- [🔐 Security](#-security)

**Project Info**
- [🗺️ Roadmap](#-roadmap)
- [📄 License](#-license)

---

## ✨ Key Features

| Domain | Capabilities |
| --- | --- |
| 🐋 **Biodiversity** | Species catalogue, sighting observations, expert-verified species links |
| 🧪 **AI Image Pipelines** | Species classification (MobileNetV3 via PyTorch) + marine-debris detection (OpenCV heuristics, YOLO-ready) |
| 🌍 **Geospatial APIs** | GeoJSON feeds, bbox & nearest queries, spatial clustering |
| 🚨 **Pollution Response** | Incident tracking, severity workflows, automated alerts |
| 💧 **Water Quality** | Manual + sensor ingestion, time-series readings, threshold alerts |
| 🪸 **Habitat Monitoring** | Reef/seagrass/mangrove boundaries, condition assessments |
| 🤝 **Conservation Projects** | Projects, field surveys, research documents |
| 🔐 **Security** | JWT auth, role-based access control (RBAC), audit logging, rate limiting |
| 📊 **Analytics** | Summary metrics, observation/pollution breakdowns, water-quality trends |
| 🖥️ **Dashboard** | React + Tailwind UI with MapLibre maps and Recharts visualizations |

---

## 🏗️ System Architecture

```mermaid
flowchart LR
  U[User Browser<br/>React + Vite Dashboard] -->|HTTPS/JSON + JWT| API[FastAPI /api/v1]
  API --> AUTH[Auth / RBAC / Rate Limit]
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
  OBS --> AI1[Species Classifier<br/>PyTorch MobileNetV3]
  POLL --> AI2[Debris Detector<br/>OpenCV heuristic / YOLO-ready]
  API --> FS[(Upload Storage)]
  SENS[Sensor Gateway / Manual Entry] -->|Authenticated ingest| WQ
```

---

## 🔄 Data Flow

```mermaid
sequenceDiagram
  participant User
  participant UI as React UI
  participant API as FastAPI
  participant AI as AI Pipeline
  participant DB as PostgreSQL / PostGIS

  User->>UI: Upload marine image
  UI->>API: POST /species/identify (JWT, multipart)
  API->>API: Validate + store image
  API->>AI: Preprocess + classify
  AI-->>API: Candidates + confidences (or model_unavailable)
  API->>DB: Save AIClassificationResult (unverified)
  API-->>UI: Result + record_id (UNVERIFIED)
  User->>UI: Expert verifies
  UI->>API: PATCH /species/classifications/{id}/verify
  API->>DB: Update status + create verified SpeciesObservation
```

---

## 🗄️ Database Schema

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

> Full details: [`docs/DATABASE_SCHEMA.md`](docs/DATABASE_SCHEMA.md)

---

## 🧰 Tech Stack

| Layer | Technologies |
| --- | --- |
| **Backend** | FastAPI, Uvicorn, SQLAlchemy 2.x, Pydantic v2, Alembic |
| **Database** | PostgreSQL 15+ with PostGIS (SQLite for dev/test) |
| **Auth & Security** | JWT (python-jose), Passlib/bcrypt, RBAC, custom rate limiter |
| **AI / ML** | PyTorch, torchvision (MobileNetV3), OpenCV, NumPy, scikit-learn |
| **Geo / Data** | GeoAlchemy2, Shapely, GeoPandas, pandas |
| **Frontend** | React 18, TypeScript, Vite, Tailwind CSS, MapLibre GL, Recharts, lucide-react |
| **Testing** | Pytest, httpx |
| **Storage** | Local upload store (configurable for S3-compatible backends) |

---

## 📁 Project Structure

```text
Ocean-Watch-AI/
├── backend/
│   ├── app/
│   │   ├── ai/            # Species classifier & debris detector pipelines
│   │   ├── api/v1/        # REST endpoints (routers + endpoints)
│   │   ├── core/          # Config, security, rate limiting
│   │   ├── db/            # Engine / session
│   │   ├── models/        # SQLAlchemy ORM models
│   │   ├── schemas/       # Pydantic request/response schemas
│   │   ├── services/      # Alerts, audit, storage, geo helpers
│   │   ├── main.py        # FastAPI application entrypoint
│   │   └── seed_demo.py   # Clearly-labeled sample data seeder
│   ├── alembic/           # Migration scaffolding (optional)
│   ├── tests/             # Pytest suite
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/    # Layout, UI primitives, route guards
│   │   ├── lib/           # API client
│   │   ├── pages/         # Dashboard & workflow screens
│   │   ├── App.tsx
│   │   └── main.tsx
│   └── package.json
├── docs/                  # Architecture, API, schema & ops docs
├── scripts/               # Helper scripts
├── .env.example
├── LICENSE
└── README.md
```

---

## ✅ Prerequisites

- **Python** 3.12+
- **Node.js** 20+ and npm
- **PostgreSQL** 15+ with the **PostGIS** extension *(optional for local dev — SQLite works out of the box)*
- **Git**

---

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/Njbalamani/OCEAN-WATCH-AI.git
cd OCEAN-WATCH-AI
```

### 2. Backend setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # Windows PowerShell
# source .venv/bin/activate          # macOS / Linux

pip install --upgrade pip
pip install -r requirements.txt

# Configure environment
Copy-Item ..\.env.example .env
# Edit .env and set SECRET_KEY + DATABASE_URL (see Environment Variables)
```

**Optional — create a PostGIS database (production-style):**

```powershell
$env:PGPASSWORD='postgres'
psql -U postgres -h localhost -c "CREATE DATABASE oceanwatch;"
psql -U postgres -h localhost -d oceanwatch -c "CREATE EXTENSION IF NOT EXISTS postgis;"
```

> For a **no-Postgres local run**, set `DATABASE_URL=sqlite+pysqlite:///./oceanwatch.db` in `.env`.
> Tables are created automatically on startup (`SQLAlchemy create_all`).

### 3. Frontend setup

```bash
cd ../frontend
npm install
```

---

## 🔧 Environment Variables

Copy `.env.example` → `backend/.env` and adjust the values:

| Variable | Description | Default |
| --- | --- | --- |
| `DATABASE_URL` | SQLAlchemy database URL | `sqlite+pysqlite:///./oceanwatch.db` |
| `SECRET_KEY` | JWT signing secret **(change in production!)** | dev placeholder |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime (minutes) | `60` |
| `APP_NAME` | Service name | `OceanWatch AI` |
| `ENVIRONMENT` | Runtime environment | `development` |
| `CORS_ORIGINS` | Comma-separated allowed origins | `http://localhost:5173,...` |
| `UPLOAD_DIR` | Local upload directory | `./uploads` |
| `MAX_UPLOAD_MB` | Max upload size (MB) | `10` |
| `RATE_LIMIT_PER_MINUTE` | Requests per minute per client | `120` |
| `REDIS_URL` | Redis URL (optional) | `redis://localhost:6379/0` |
| `VITE_API_BASE_URL` | Frontend → backend base URL | `http://localhost:8000/api/v1` |

---

## ▶️ Running the Application

### Backend

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m app.seed_demo      # optional: load clearly-labeled DEMO data
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API root: <http://localhost:8000>
- Interactive docs (Swagger UI): <http://localhost:8000/docs>
- Health check: <http://localhost:8000/health>

### Frontend

```powershell
cd frontend
npm run dev
```

- UI: <http://localhost:5173>

### Production build

```powershell
cd frontend
npm run build      # outputs static assets to dist/
```

---

## 👤 Default Development Users

Created by `python -m app.seed_demo`:

| Role | Email | Password |
| --- | --- | --- |
| Admin | `admin@oceanwatch.local` | `AdminPass123!` |
| Scientist | `scientist@oceanwatch.local` | `SciencePass123!` |

> ⚠️ These are **development-only** credentials. Change or remove them before any real deployment.

---

## 🔌 API Reference

All routes are prefixed with **`/api/v1`**. Most require a `Bearer` JWT.

| Group | Method & Path | Description |
| --- | --- | --- |
| **Auth** | `POST /auth/login` | Obtain JWT |
| | `POST /auth/register` | Register user (admin only) |
| | `GET /auth/me` | Current user profile |
| **Observations** | `GET/POST /observations` | List / create observations |
| | `GET /observations/{id}` | Get one observation |
| | `PATCH /observations/{id}/verify` | Verify observation |
| | `POST /observations/upload-image` | Upload observation image |
| **Species** | `GET/POST /species` | Catalogue list / create |
| | `POST /species/identify` | AI species identification (unverified) |
| | `GET /species/classifications` | List AI results |
| | `PATCH /species/classifications/{id}/verify` | Expert verify AI result |
| | `GET/POST /species/observations` | Species observation links |
| **Pollution** | `GET/POST /pollution/incidents` | Incidents list / create |
| | `PATCH /pollution/incidents/{id}` | Update incident status |
| | `POST /pollution/detect` | AI debris detection (unverified) |
| | `GET /pollution/detections` | List debris detections |
| | `PATCH /pollution/detections/{id}/verify` | Verify detection |
| **Water Quality** | `GET/POST /water-quality` | Readings list / create |
| | `POST /water-quality/ingest` | Sensor ingestion |
| **Sensors** | `GET/POST /sensors` | Sensors list / create |
| | `PATCH /sensors/{id}` | Update sensor |
| | `GET/POST /sensors/events` | Sensor events |
| **Habitats** | `GET/POST /habitats` | Habitats list / create |
| | `GET/POST /habitats/assessments` | Habitat assessments |
| **Projects** | `GET/POST /projects` | Projects list / create |
| | `PATCH /projects/{id}` | Update project |
| | `GET/POST /projects/surveys` | Field surveys |
| **Alerts** | `GET /alerts` | List alerts |
| | `PATCH /alerts/{id}` | Update alert status |
| **Geo** | `GET /geo/observations` | GeoJSON observations |
| | `GET /geo/incidents` | GeoJSON pollution incidents |
| | `GET /geo/habitats` | GeoJSON habitats |
| | `GET /geo/sensors` | GeoJSON sensors |
| **Analytics** | `GET /analytics/summary` | Summary metrics |
| | `GET /analytics/observations-by-type` | Observation breakdown |
| | `GET /analytics/pollution-by-severity` | Pollution breakdown |
| | `GET /analytics/water-quality-trends` | Water-quality trends |
| **Admin** | `GET/POST /admin/organizations` | Organizations |
| | `GET /admin/audit-logs` | Audit trail |
| **Documents** | `GET/POST /documents` | Research documents |

> Full details: [`docs/API_DOCUMENTATION.md`](docs/API_DOCUMENTATION.md) or the live Swagger UI at `/docs`.

---

## 🧪 Testing

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
$env:DATABASE_URL='sqlite+pysqlite:///./test.db'
pytest -q
```

The suite covers auth/RBAC, observation CRUD + verification, species & debris AI endpoints,
water-quality thresholds, alerts, geo feeds and analytics.

---

## 🤖 AI Models & Data Integrity

OceanWatch AI **never fabricates scientific measurements, live sensor feeds, or species confirmations.**

- **Species classification** uses a pretrained *MobileNetV3* ImageNet model when weights are available,
  producing **visual-similarity candidates only**. If weights are unavailable, it returns an explicit
  `model_unavailable` result — it does **not** guess.
- **Debris detection** uses an OpenCV color/contour heuristic pipeline that flags **candidate regions**.
  The confidence is a documented *heuristic score*, not a model probability. The code is structured so a
  trained YOLOv8/Detectron2 model can be plugged in.
- Every AI output is stored as **`verification_status = unverified`** with model name/version and input
  trace. Records only become `verified` after **human expert review**.
- Any seeded/sample records are explicitly labeled **`is_sample = true`**.

See [`docs/AI_MODEL_DOCUMENTATION.md`](docs/AI_MODEL_DOCUMENTATION.md).

---

## 🔐 Security

- JWT-based authentication with configurable expiry.
- Role-based access control: `admin`, `scientist`, `analyst`, `viewer`.
- Per-client rate limiting middleware.
- Upload type & size validation; images served from a controlled static directory.
- Full **audit log** of sensitive actions (login, create, verify, AI runs).
- Passwords hashed with bcrypt.

See [`docs/SECURITY_DOCUMENTATION.md`](docs/SECURITY_DOCUMENTATION.md).

---

## 🗺️ Roadmap

- [ ] Native PostGIS geometry columns + spatial indexes in production migrations
- [ ] S3-compatible object storage for uploads
- [ ] Real-time sensor streaming (WebSocket / MQTT)
- [ ] Trained marine-species & YOLO debris model integration
- [ ] Offline-capable mobile data-collection app
- [ ] TimescaleDB hypertables for high-volume water-quality series

---

## 📄 License

This project is licensed under the **MIT License**.

**Copyright © 2026 N J Bala Manikantan.**

See the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Built with ❤️ for healthier oceans · <b>OceanWatch AI</b>
</p>
