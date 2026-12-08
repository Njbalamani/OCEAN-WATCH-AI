from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, Any, List
from datetime import datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    full_name: str


class LoginRequest(BaseModel):
    email: str
    password: str


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str = Field(min_length=8)
    role: str = "viewer"
    organization_id: Optional[int] = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    organization_id: Optional[int] = None


class OrganizationIn(BaseModel):
    name: str
    org_type: Optional[str] = None
    country: Optional[str] = None


class OrganizationOut(OrganizationIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class ObservationIn(BaseModel):
    observation_type: str = "other"
    title: str
    notes: Optional[str] = None
    observer_name: Optional[str] = None
    observed_at: datetime
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    environmental_conditions: Optional[dict[str, Any]] = None
    image_path: Optional[str] = None
    is_sample: bool = False
    organization_id: Optional[int] = None


class ObservationOut(ObservationIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    verification_status: str
    created_by: Optional[int] = None
    created_at: datetime


class SpeciesIn(BaseModel):
    scientific_name: str
    common_name: Optional[str] = None
    category: Optional[str] = None
    conservation_status: Optional[str] = None
    description: Optional[str] = None


class SpeciesOut(SpeciesIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class SpeciesObservationIn(BaseModel):
    observation_id: int
    species_id: Optional[int] = None
    predicted_label: Optional[str] = None
    confidence: Optional[float] = Field(default=None, ge=0, le=1)
    verification_status: str = "unverified"
    notes: Optional[str] = None


class SpeciesObservationOut(SpeciesObservationIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class PollutionIncidentIn(BaseModel):
    title: str
    incident_type: str
    description: Optional[str] = None
    severity: str = "medium"
    status: str = "reported"
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    observed_at: datetime
    image_path: Optional[str] = None
    response_notes: Optional[str] = None
    is_sample: bool = False


class PollutionIncidentOut(PollutionIncidentIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    reported_by: Optional[int] = None
    created_at: datetime


class DebrisDetectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    incident_id: Optional[int]
    image_path: str
    model_name: str
    model_version: Optional[str]
    detections: list[dict[str, Any]]
    detection_count: int
    verification_status: str
    is_sample: bool
    created_at: datetime


class SensorIn(BaseModel):
    name: str
    sensor_type: str
    manufacturer: Optional[str] = None
    status: str = "active"
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    installed_at: Optional[datetime] = None
    config: Optional[dict[str, Any]] = None
    is_sample: bool = False


class SensorOut(SensorIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class WaterQualityIn(BaseModel):
    sensor_id: Optional[int] = None
    observation_id: Optional[int] = None
    recorded_at: datetime
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    temperature_c: Optional[float] = None
    ph: Optional[float] = None
    dissolved_oxygen_mg_l: Optional[float] = None
    salinity_psu: Optional[float] = None
    turbidity_ntu: Optional[float] = None
    extra_metrics: Optional[dict[str, Any]] = None
    is_sample: bool = False
    source: str = "manual"


class WaterQualityOut(WaterQualityIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class SensorEventIn(BaseModel):
    sensor_id: int
    event_type: str
    message: Optional[str] = None
    severity: str = "low"


class SensorEventOut(SensorEventIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class HabitatIn(BaseModel):
    name: str
    habitat_type: str
    description: Optional[str] = None
    boundary_geojson: Optional[dict[str, Any]] = None
    area_km2: Optional[float] = None
    condition: str = "unknown"
    is_sample: bool = False


class HabitatOut(HabitatIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class HabitatAssessmentIn(BaseModel):
    habitat_id: int
    assessed_at: datetime
    assessor_name: Optional[str] = None
    condition_score: Optional[float] = Field(default=None, ge=0, le=100)
    condition_label: Optional[str] = None
    notes: Optional[str] = None
    metrics: Optional[dict[str, Any]] = None
    is_sample: bool = False


class HabitatAssessmentOut(HabitatAssessmentIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class ProjectIn(BaseModel):
    name: str
    description: Optional[str] = None
    objectives: Optional[list[str]] = None
    status: str = "planned"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    lead_organization_id: Optional[int] = None
    is_sample: bool = False


class ProjectOut(ProjectIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class FieldSurveyIn(BaseModel):
    project_id: int
    title: str
    survey_date: datetime
    location_name: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    team: Optional[list[str]] = None
    findings: Optional[str] = None


class FieldSurveyOut(FieldSurveyIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    alert_type: str
    severity: str
    status: str
    title: str
    message: str
    reason: str
    source_type: Optional[str]
    source_id: Optional[int]
    latitude: Optional[float]
    longitude: Optional[float]
    is_sample: bool
    created_at: datetime


class AlertUpdate(BaseModel):
    status: str
