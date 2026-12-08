# Installation Guide - OceanWatch AI (PowerShell)

## Prerequisites
- Python 3.12+
- Node.js 20+
- PostgreSQL 15+ with PostGIS

## 1. Database
```powershell
$env:PGPASSWORD='postgres'
psql -U postgres -h localhost -c "CREATE DATABASE oceanwatch;"
psql -U postgres -h localhost -d oceanwatch -c "CREATE EXTENSION IF NOT EXISTS postgis;"
```

## 2. Backend
```powershell
cd D:\OceanWatch-AI\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item ..\.env.example .env
# Edit .env: set DATABASE_URL and SECRET_KEY
# Example DATABASE_URL: postgresql+psycopg://postgres:postgres@localhost:5432/oceanwatch
python -m app.seed_demo   # optional sample data (labeled DEMO)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 3. Frontend
```powershell
cd D:\OceanWatch-AI\frontend
npm install
# optional: copy/edit env
# echo "VITE_API_BASE_URL=http://localhost:8000/api/v1" > .env
npm run dev
```

## 4. Open
- UI: http://localhost:5173
- API docs: http://localhost:8000/docs

## Notes
- The platform works with SQLite for local tests; use PostgreSQL+PostGIS for full spatial features.
- TimescaleDB: optionally convert `water_quality_readings` to a hypertable (see docs).
