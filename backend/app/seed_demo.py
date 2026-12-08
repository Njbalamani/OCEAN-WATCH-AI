"""Seed clearly-labeled demo/sample data. NO real sensor feeds or fabricated scientific confirmations."""
from datetime import datetime, timedelta, timezone
from app.db.session import SessionLocal, engine, Base
from app.models.models import *
from app.core.security import get_password_hash

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(User).filter(User.email=="admin@oceanwatch.local").first():
            print("Seed already present.")
            return
        org = ResearchOrganization(name="Pacific Marine Institute (Sample)", org_type="Research Institute", country="Fiji")
        db.add(org); db.flush()
        admin = User(email="admin@oceanwatch.local", full_name="Admin User", hashed_password=get_password_hash("AdminPass123!"), role="admin", organization_id=org.id)
        sci = User(email="scientist@oceanwatch.local", full_name="Sample Scientist", hashed_password=get_password_hash("SciencePass123!"), role="scientist", organization_id=org.id)
        db.add_all([admin, sci]); db.flush()

        species = [
            Species(scientific_name="Chelonia mydas", common_name="Green sea turtle", category="reptile", conservation_status="Endangered"),
            Species(scientific_name="Amphiprion ocellaris", common_name="Clown anemonefish", category="fish", conservation_status="Least Concern"),
            Species(scientific_name="Acropora cervicornis", common_name="Staghorn coral", category="coral", conservation_status="Critically Endangered"),
        ]
        db.add_all(species); db.flush()

        now = datetime.now(timezone.utc)
        obs = [
            MarineObservation(observation_type="species", title="Sample turtle sighting (DEMO)", notes="Sample record for UI/demo only.", observer_name="Demo Observer",
                              observed_at=now-timedelta(days=2), latitude=-18.14, longitude=178.44, location_geojson={"type":"Point","coordinates":[178.44,-18.14]},
                              environmental_conditions={"sea_state":"calm"}, verification_status="pending_review", is_sample=True, organization_id=org.id, created_by=sci.id),
            MarineObservation(observation_type="pollution", title="Sample coastal debris observation (DEMO)", notes="Sample record.", observer_name="Demo Observer",
                              observed_at=now-timedelta(days=1), latitude=-17.77, longitude=177.95, location_geojson={"type":"Point","coordinates":[177.95,-17.77]},
                              environmental_conditions={"wind":"moderate"}, verification_status="unverified", is_sample=True, organization_id=org.id, created_by=sci.id),
        ]
        db.add_all(obs); db.flush()

        db.add(SpeciesObservation(observation_id=obs[0].id, species_id=species[0].id, predicted_label="Chelonia mydas", confidence=0.0,
                                  verification_status="pending_review", notes="Sample link - not an AI-confirmed identification."))

        inc = [
            PollutionIncident(title="Sample plastic accumulation (DEMO)", incident_type="plastic", description="Sample incident for demo.", severity="high", status="reported",
                              latitude=-17.8, longitude=177.9, location_geojson={"type":"Point","coordinates":[177.9,-17.8]}, observed_at=now-timedelta(hours=12), is_sample=True, reported_by=sci.id),
            PollutionIncident(title="Sample floating waste report (DEMO)", incident_type="floating_waste", description="Sample incident.", severity="medium", status="responding",
                              latitude=-18.0, longitude=178.2, location_geojson={"type":"Point","coordinates":[178.2,-18.0]}, observed_at=now-timedelta(days=3), is_sample=True, reported_by=sci.id),
        ]
        db.add_all(inc)

        sensor = MonitoringSensor(name="Sample Buoy A (DEMO)", sensor_type="buoy", manufacturer="DemoSense", status="active", latitude=-18.1, longitude=178.3,
                                  location_geojson={"type":"Point","coordinates":[178.3,-18.1]}, installed_at=now-timedelta(days=120), is_sample=True, config={"note":"Sample sensor record, not live"})
        db.add(sensor); db.flush()

        readings = []
        for i in range(10):
            readings.append(WaterQualityReading(sensor_id=sensor.id, recorded_at=now-timedelta(hours=12*i), latitude=-18.1, longitude=178.3,
                              temperature_c=26.5 + i*0.1, ph=8.1, dissolved_oxygen_mg_l=6.8 - i*0.05, salinity_psu=35.0, turbidity_ntu=2.0 + i*0.3,
                              is_sample=True, source="manual"))
        db.add_all(readings)

        hab = MarineHabitat(name="Sample Coral Reef Zone (DEMO)", habitat_type="coral_reef", description="Sample habitat boundary.", condition="fair", is_sample=True,
                            boundary_geojson={"type":"Polygon","coordinates":[[[178.40,-18.20],[178.50,-18.20],[178.50,-18.10],[178.40,-18.10],[178.40,-18.20]]]})
        db.add(hab); db.flush()
        db.add(HabitatAssessment(habitat_id=hab.id, assessed_at=now-timedelta(days=10), assessor_name="Demo Assessor", condition_score=62.0, condition_label="fair",
                                 notes="Sample assessment record.", is_sample=True))

        proj = ConservationProject(name="Sample Reef Restoration (DEMO)", description="Sample conservation project.", objectives=["Survey reef", "Remove debris"],
                                   status="active", start_date=now-timedelta(days=30), lead_organization_id=org.id, is_sample=True)
        db.add(proj); db.flush()
        db.add(FieldSurvey(project_id=proj.id, title="Sample baseline survey (DEMO)", survey_date=now-timedelta(days=7), location_name="Sample Site", latitude=-18.15, longitude=178.42,
                           team=["Demo A","Demo B"], findings="Sample findings record."))

        db.add(EnvironmentalAlert(alert_type="pollution_incident", severity="high", status="open", title="Sample high-priority incident (DEMO)",
                                  message="Sample plastic accumulation (DEMO)", reason="Sample alert created by seed to demonstrate alert workflow. Not a real incident.",
                                  source_type="pollution_incident", source_id=1, latitude=-17.8, longitude=177.9, is_sample=True))

        db.commit()
        print("Seeded sample data (all labeled DEMO/sample).")
    finally:
        db.close()

if __name__ == "__main__":
    seed()
