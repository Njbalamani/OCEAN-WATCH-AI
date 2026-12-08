# Testing Guide - OceanWatch AI

## Backend tests (Pytest)
```powershell
cd D:\OceanWatch-AI\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DATABASE_URL='sqlite+pysqlite:///./test_oceanwatch.db'
pytest -q
```

## What is covered
- Auth login/me
- Observation create/list/verify
- Species creation + classification endpoint (unverified result handling)
- Pollution incident creation + debris detection endpoint
- Water-quality ingestion + threshold alert generation
- Sensor event alert generation
- GeoJSON endpoint and analytics summary
- RBAC (viewer cannot create observations)

## Frontend build check
```powershell
cd D:\OceanWatch-AI\frontend
npm install
npm run build
```
