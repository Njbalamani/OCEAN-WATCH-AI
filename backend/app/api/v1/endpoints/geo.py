from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.models.models import MarineObservation, PollutionIncident, MarineHabitat, MonitoringSensor
from app.core.security import get_current_user
from app.services.geo import bbox_filter_query

router = APIRouter(prefix="/geo", tags=["geo"])

@router.get("/observations")
def observations_geo(
    min_lon: float = Query(-180), min_lat: float = Query(-90),
    max_lon: float = Query(180), max_lat: float = Query(90),
    observation_type: Optional[str] = None,
    db: Session = Depends(get_db), current=Depends(get_current_user)
):
    q = db.query(MarineObservation)
    q = bbox_filter_query(q, MarineObservation, min_lon, min_lat, max_lon, max_lat)
    if observation_type: q = q.filter(MarineObservation.observation_type == observation_type)
    rows = q.limit(2000).all()
    return {"type":"FeatureCollection","features":[
        {"type":"Feature","geometry":{"type":"Point","coordinates":[r.longitude,r.latitude]},
         "properties":{"id":r.id,"title":r.title,"type":r.observation_type,"status":r.verification_status,"observed_at":r.observed_at.isoformat(),"is_sample":r.is_sample}}
        for r in rows
    ]}

@router.get("/incidents")
def incidents_geo(db: Session = Depends(get_db), current=Depends(get_current_user)):
    rows = db.query(PollutionIncident).limit(2000).all()
    return {"type":"FeatureCollection","features":[
        {"type":"Feature","geometry":{"type":"Point","coordinates":[r.longitude,r.latitude]},
         "properties":{"id":r.id,"title":r.title,"incident_type":r.incident_type,"severity":r.severity,"status":r.status,"is_sample":r.is_sample}}
        for r in rows
    ]}

@router.get("/habitats")
def habitats_geo(db: Session = Depends(get_db), current=Depends(get_current_user)):
    rows = db.query(MarineHabitat).all()
    features = []
    for r in rows:
        if r.boundary_geojson:
            features.append({"type":"Feature","geometry":r.boundary_geojson,"properties":{"id":r.id,"name":r.name,"habitat_type":r.habitat_type,"condition":r.condition,"is_sample":r.is_sample}})
    return {"type":"FeatureCollection","features":features}

@router.get("/sensors")
def sensors_geo(db: Session = Depends(get_db), current=Depends(get_current_user)):
    rows = db.query(MonitoringSensor).filter(MonitoringSensor.latitude.isnot(None)).all()
    return {"type":"FeatureCollection","features":[
        {"type":"Feature","geometry":{"type":"Point","coordinates":[r.longitude,r.latitude]},
         "properties":{"id":r.id,"name":r.name,"sensor_type":r.sensor_type,"status":r.status,"is_sample":r.is_sample}}
        for r in rows
    ]}
