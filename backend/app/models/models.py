from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, JSON, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base
import enum


class RoleEnum(str, enum.Enum):
    admin = "admin"
    scientist = "scientist"
    analyst = "analyst"
    viewer = "viewer"


class ObservationType(str, enum.Enum):
    species = "species"
    pollution = "pollution"
    habitat = "habitat"
    water_quality = "water_quality"
    other = "other"


class VerificationStatus(str, enum.Enum):
    unverified = "unverified"
    pending_review = "pending_review"
    verified = "verified"
    rejected = "rejected"


class Severity(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class AlertStatus(str, enum.Enum):
    open = "open"
    acknowledged = "acknowledged"
    resolved = "resolved"


class ResearchOrganization(Base):
    __tablename__ = "research_organizations"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), unique=True, nullable=False)
    org_type = Column(String(100), nullable=True)
    country = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    users = relationship("User", back_populates="organization")


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(200), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default=RoleEnum.viewer.value, nullable=False)
    is_active = Column(Boolean, default=True)
    organization_id = Column(Integer, ForeignKey("research_organizations.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    organization = relationship("ResearchOrganization", back_populates="users")


class MarineObservation(Base):
    __tablename__ = "marine_observations"
    id = Column(Integer, primary_key=True)
    observation_type = Column(String(50), nullable=False, default=ObservationType.other.value)
    title = Column(String(255), nullable=False)
    notes = Column(Text, nullable=True)
    observer_name = Column(String(200), nullable=True)
    observed_at = Column(DateTime(timezone=True), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    # Geometry is used when PostGIS is available; kept nullable for SQLite tests
    location_geojson = Column(JSON, nullable=True)  # {"type":"Point","coordinates":[lon,lat]}
    environmental_conditions = Column(JSON, nullable=True)
    image_path = Column(String(500), nullable=True)
    verification_status = Column(String(50), default=VerificationStatus.unverified.value)
    is_sample = Column(Boolean, default=False)
    organization_id = Column(Integer, ForeignKey("research_organizations.id"), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (Index("ix_obs_type_time", "observation_type", "observed_at"),)


class Species(Base):
    __tablename__ = "species"
    id = Column(Integer, primary_key=True)
    scientific_name = Column(String(255), unique=True, nullable=False)
    common_name = Column(String(255), nullable=True)
    category = Column(String(100), nullable=True)  # fish, mammal, coral, etc.
    conservation_status = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SpeciesObservation(Base):
    __tablename__ = "species_observations"
    id = Column(Integer, primary_key=True)
    observation_id = Column(Integer, ForeignKey("marine_observations.id"), nullable=False)
    species_id = Column(Integer, ForeignKey("species.id"), nullable=True)
    predicted_label = Column(String(255), nullable=True)
    confidence = Column(Float, nullable=True)
    verification_status = Column(String(50), default=VerificationStatus.unverified.value)
    verified_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    observation = relationship("MarineObservation")
    species = relationship("Species")


class AIClassificationResult(Base):
    __tablename__ = "ai_classification_results"
    id = Column(Integer, primary_key=True)
    observation_id = Column(Integer, ForeignKey("marine_observations.id"), nullable=True)
    task_type = Column(String(50), nullable=False)  # species_classification / debris_detection
    model_name = Column(String(200), nullable=False)
    model_version = Column(String(100), nullable=True)
    input_image_path = Column(String(500), nullable=False)
    predictions = Column(JSON, nullable=False)
    top_label = Column(String(255), nullable=True)
    top_confidence = Column(Float, nullable=True)
    verification_status = Column(String(50), default=VerificationStatus.unverified.value)
    is_sample = Column(Boolean, default=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class PollutionIncident(Base):
    __tablename__ = "pollution_incidents"
    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    incident_type = Column(String(100), nullable=False)  # plastic, oil_spill, floating_waste, coastal
    description = Column(Text, nullable=True)
    severity = Column(String(50), default=Severity.medium.value)
    status = Column(String(50), default="reported")  # reported, responding, resolved
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    location_geojson = Column(JSON, nullable=True)  # {"type":"Point","coordinates":[lon,lat]}
    observed_at = Column(DateTime(timezone=True), nullable=False)
    image_path = Column(String(500), nullable=True)
    response_notes = Column(Text, nullable=True)
    is_sample = Column(Boolean, default=False)
    reported_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class DebrisDetection(Base):
    __tablename__ = "debris_detections"
    id = Column(Integer, primary_key=True)
    incident_id = Column(Integer, ForeignKey("pollution_incidents.id"), nullable=True)
    image_path = Column(String(500), nullable=False)
    model_name = Column(String(200), nullable=False)
    model_version = Column(String(100), nullable=True)
    detections = Column(JSON, nullable=False)  # list of {label, confidence, bbox}
    detection_count = Column(Integer, default=0)
    verification_status = Column(String(50), default=VerificationStatus.unverified.value)
    is_sample = Column(Boolean, default=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class MonitoringSensor(Base):
    __tablename__ = "monitoring_sensors"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    sensor_type = Column(String(100), nullable=False)  # buoy, coastal_station, ctd
    manufacturer = Column(String(200), nullable=True)
    status = Column(String(50), default="active")  # active, maintenance, offline
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    location_geojson = Column(JSON, nullable=True)  # {"type":"Point","coordinates":[lon,lat]}
    installed_at = Column(DateTime(timezone=True), nullable=True)
    config = Column(JSON, nullable=True)
    is_sample = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class WaterQualityReading(Base):
    __tablename__ = "water_quality_readings"
    id = Column(Integer, primary_key=True)
    sensor_id = Column(Integer, ForeignKey("monitoring_sensors.id"), nullable=True)
    observation_id = Column(Integer, ForeignKey("marine_observations.id"), nullable=True)
    recorded_at = Column(DateTime(timezone=True), nullable=False, index=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    temperature_c = Column(Float, nullable=True)
    ph = Column(Float, nullable=True)
    dissolved_oxygen_mg_l = Column(Float, nullable=True)
    salinity_psu = Column(Float, nullable=True)
    turbidity_ntu = Column(Float, nullable=True)
    extra_metrics = Column(JSON, nullable=True)
    is_sample = Column(Boolean, default=False)
    source = Column(String(50), default="manual")  # manual / sensor_api
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SensorEvent(Base):
    __tablename__ = "sensor_events"
    id = Column(Integer, primary_key=True)
    sensor_id = Column(Integer, ForeignKey("monitoring_sensors.id"), nullable=False)
    event_type = Column(String(100), nullable=False)  # heartbeat, fault, calibration, offline
    message = Column(Text, nullable=True)
    severity = Column(String(50), default=Severity.low.value)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class MarineHabitat(Base):
    __tablename__ = "marine_habitats"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    habitat_type = Column(String(100), nullable=False)  # coral_reef, seagrass, mangrove
    description = Column(Text, nullable=True)
    boundary_geojson = Column(JSON, nullable=True)  # GeoJSON polygon
    area_km2 = Column(Float, nullable=True)
    condition = Column(String(100), default="unknown")
    is_sample = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class HabitatAssessment(Base):
    __tablename__ = "habitat_assessments"
    id = Column(Integer, primary_key=True)
    habitat_id = Column(Integer, ForeignKey("marine_habitats.id"), nullable=False)
    assessed_at = Column(DateTime(timezone=True), nullable=False)
    assessor_name = Column(String(200), nullable=True)
    condition_score = Column(Float, nullable=True)  # 0-100
    condition_label = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)
    metrics = Column(JSON, nullable=True)
    is_sample = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ConservationProject(Base):
    __tablename__ = "conservation_projects"
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    objectives = Column(JSON, nullable=True)
    status = Column(String(50), default="planned")  # planned, active, completed, on_hold
    start_date = Column(DateTime(timezone=True), nullable=True)
    end_date = Column(DateTime(timezone=True), nullable=True)
    lead_organization_id = Column(Integer, ForeignKey("research_organizations.id"), nullable=True)
    is_sample = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class FieldSurvey(Base):
    __tablename__ = "field_surveys"
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("conservation_projects.id"), nullable=False)
    title = Column(String(255), nullable=False)
    survey_date = Column(DateTime(timezone=True), nullable=False)
    location_name = Column(String(255), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    team = Column(JSON, nullable=True)
    findings = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class EnvironmentalAlert(Base):
    __tablename__ = "environmental_alerts"
    id = Column(Integer, primary_key=True)
    alert_type = Column(String(100), nullable=False)
    severity = Column(String(50), default=Severity.medium.value)
    status = Column(String(50), default=AlertStatus.open.value)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    reason = Column(Text, nullable=False)
    source_type = Column(String(100), nullable=True)  # reading, incident, sensor, observation
    source_id = Column(Integer, nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    is_sample = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ResearchDocument(Base):
    __tablename__ = "research_documents"
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("conservation_projects.id"), nullable=True)
    title = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=True)
    action = Column(String(100), nullable=False)
    resource_type = Column(String(100), nullable=False)
    resource_id = Column(String(100), nullable=True)
    detail = Column(JSON, nullable=True)
    ip_address = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
