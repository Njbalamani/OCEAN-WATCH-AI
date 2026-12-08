from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.session import get_db
from app.models.models import (MarineObservation, SpeciesObservation, PollutionIncident, DebrisDetection,
    WaterQualityReading, ConservationProject, MarineHabitat, EnvironmentalAlert, MonitoringSensor)
from app.core.security import get_current_user

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/summary")
def summary(db: Session = Depends(get_db), current=Depends(get_current_user)):
    return {
        "total_observations": db.query(func.count(MarineObservation.id)).scalar() or 0,
        "verified_species_records": db.query(func.count(SpeciesObservation.id)).filter(SpeciesObservation.verification_status=="verified").scalar() or 0,
        "pollution_incidents": db.query(func.count(PollutionIncident.id)).scalar() or 0,
        "open_incidents": db.query(func.count(PollutionIncident.id)).filter(PollutionIncident.status!="resolved").scalar() or 0,
        "debris_detections": db.query(func.count(DebrisDetection.id)).scalar() or 0,
        "water_quality_readings": db.query(func.count(WaterQualityReading.id)).scalar() or 0,
        "active_projects": db.query(func.count(ConservationProject.id)).filter(ConservationProject.status=="active").scalar() or 0,
        "habitats_monitored": db.query(func.count(MarineHabitat.id)).scalar() or 0,
        "open_alerts": db.query(func.count(EnvironmentalAlert.id)).filter(EnvironmentalAlert.status=="open").scalar() or 0,
        "sensors_total": db.query(func.count(MonitoringSensor.id)).scalar() or 0,
    }

@router.get("/observations-by-type")
def observations_by_type(db: Session = Depends(get_db), current=Depends(get_current_user)):
    rows = db.query(MarineObservation.observation_type, func.count(MarineObservation.id)).group_by(MarineObservation.observation_type).all()
    return [{"type": r[0], "count": r[1]} for r in rows]

@router.get("/pollution-by-severity")
def pollution_by_severity(db: Session = Depends(get_db), current=Depends(get_current_user)):
    rows = db.query(PollutionIncident.severity, func.count(PollutionIncident.id)).group_by(PollutionIncident.severity).all()
    return [{"severity": r[0], "count": r[1]} for r in rows]

@router.get("/water-quality-trends")
def water_quality_trends(limit: int = 200, db: Session = Depends(get_db), current=Depends(get_current_user)):
    rows = db.query(WaterQualityReading).order_by(WaterQualityReading.recorded_at.desc()).limit(min(limit,1000)).all()
    rows = list(reversed(rows))
    return [
        {"recorded_at": r.recorded_at.isoformat(), "temperature_c": r.temperature_c, "ph": r.ph,
         "dissolved_oxygen_mg_l": r.dissolved_oxygen_mg_l, "salinity_psu": r.salinity_psu, "turbidity_ntu": r.turbidity_ntu}
        for r in rows
    ]
