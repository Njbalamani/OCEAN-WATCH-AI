from sqlalchemy.orm import Session
from app.models.models import EnvironmentalAlert, WaterQualityReading, SensorEvent, PollutionIncident


WQ_THRESHOLDS = {
    "temperature_c": {"min": -2, "max": 35, "label": "Water temperature"},
    "ph": {"min": 7.5, "max": 8.5, "label": "pH"},
    "dissolved_oxygen_mg_l": {"min": 4.0, "max": 14.0, "label": "Dissolved oxygen"},
    "salinity_psu": {"min": 10.0, "max": 40.0, "label": "Salinity"},
    "turbidity_ntu": {"min": 0.0, "max": 50.0, "label": "Turbidity"},
}


def _create_alert(db: Session, **kwargs):
    # de-duplicate open alerts for same source
    exists = db.query(EnvironmentalAlert).filter(
        EnvironmentalAlert.source_type == kwargs.get("source_type"),
        EnvironmentalAlert.source_id == kwargs.get("source_id"),
        EnvironmentalAlert.alert_type == kwargs.get("alert_type"),
        EnvironmentalAlert.status == "open",
    ).first()
    if exists:
        return exists
    alert = EnvironmentalAlert(**kwargs)
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


def evaluate_water_quality(db: Session, reading: WaterQualityReading):
    alerts = []
    for field, rule in WQ_THRESHOLDS.items():
        value = getattr(reading, field)
        if value is None:
            continue
        if value < rule["min"] or value > rule["max"]:
            reason = f"{rule['label']} value {value} is outside configured range [{rule['min']}, {rule['max']}]. Source reading id={reading.id} at {reading.recorded_at.isoformat()}."
            alerts.append(_create_alert(
                db,
                alert_type="water_quality_threshold",
                severity="high" if field in ("dissolved_oxygen_mg_l", "ph") else "medium",
                title=f"Water quality threshold exceeded: {rule['label']}",
                message=f"{rule['label']} reading is out of expected range.",
                reason=reason,
                source_type="water_quality_reading",
                source_id=reading.id,
                latitude=reading.latitude,
                longitude=reading.longitude,
                is_sample=reading.is_sample,
            ))
    return alerts


def evaluate_sensor_event(db: Session, event: SensorEvent):
    if event.event_type in {"fault", "offline"} or event.severity in {"high", "critical"}:
        reason = f"Sensor event (id={event.id}, sensor_id={event.sensor_id}) reported type='{event.event_type}' severity='{event.severity}'. Message: {event.message or 'n/a'}."
        return _create_alert(
            db,
            alert_type="sensor_health",
            severity=event.severity if event.severity in {"medium", "high", "critical"} else "medium",
            title=f"Sensor health alert: {event.event_type}",
            message="A sensor reported a fault/offline/critical event.",
            reason=reason,
            source_type="sensor_event",
            source_id=event.id,
        )
    return None


def evaluate_pollution_incident(db: Session, incident: PollutionIncident):
    if incident.severity in {"high", "critical"}:
        reason = f"Pollution incident id={incident.id} ('{incident.title}') was reported with severity '{incident.severity}' and type '{incident.incident_type}' at ({incident.latitude}, {incident.longitude})."
        return _create_alert(
            db,
            alert_type="pollution_incident",
            severity=incident.severity,
            title=f"High-priority pollution incident: {incident.incident_type}",
            message=incident.title,
            reason=reason,
            source_type="pollution_incident",
            source_id=incident.id,
            latitude=incident.latitude,
            longitude=incident.longitude,
            is_sample=incident.is_sample,
        )
    return None
