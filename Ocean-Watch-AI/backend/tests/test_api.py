from datetime import datetime, timezone
from tests.conftest import client, auth_header, make_image_bytes

def test_auth_and_me():
    h = auth_header("admin@test.local")
    r = client.get("/api/v1/auth/me", headers=h)
    assert r.status_code == 200
    assert r.json()["role"] == "admin"

def test_observation_crud_and_verify():
    h = auth_header("sci@test.local")
    payload = {
        "observation_type":"species","title":"Test Obs","notes":"n","observer_name":"tester",
        "observed_at": datetime.now(timezone.utc).isoformat(),"latitude":-18.1,"longitude":178.4,
        "environmental_conditions":{"sea":"calm"},"is_sample":True
    }
    r = client.post("/api/v1/observations", json=payload, headers=h)
    assert r.status_code == 200
    obs_id = r.json()["id"]
    r2 = client.get("/api/v1/observations", headers=h)
    assert any(o["id"]==obs_id for o in r2.json())
    r3 = client.patch(f"/api/v1/observations/{obs_id}/verify?status=verified", headers=auth_header("admin@test.local"))
    assert r3.status_code == 200
    assert r3.json()["verification_status"] == "verified"

def test_species_and_classification_api():
    h = auth_header("sci@test.local")
    # create species
    r = client.post("/api/v1/species", json={"scientific_name":"Testus fishus","common_name":"Test fish","category":"fish"}, headers=h)
    assert r.status_code == 200
    # classification endpoint (no real model weights may be present -> transparent result)
    img = make_image_bytes()
    files = {"file": ("fish.png", img, "image/png")}
    r2 = client.post("/api/v1/species/identify", files=files, headers=h)
    assert r2.status_code == 200
    body = r2.json()
    assert body["verification_status"] == "unverified"
    assert "result" in body
    # list classifications
    r3 = client.get("/api/v1/species/classifications", headers=h)
    assert r3.status_code == 200
    assert isinstance(r3.json(), list)

def test_pollution_incident_and_debris_detection():
    h = auth_header("sci@test.local")
    payload = {"title":"Plastic spill","incident_type":"plastic","description":"test","severity":"high","status":"reported",
               "latitude":-17.7,"longitude":177.9,"observed_at": datetime.now(timezone.utc).isoformat(),"is_sample":True}
    r = client.post("/api/v1/pollution/incidents", json=payload, headers=h)
    assert r.status_code == 200
    inc_id = r.json()["id"]
    # detection
    img = make_image_bytes((255,200,0))
    files = {"file": ("debris.png", img, "image/png")}
    r2 = client.post(f"/api/v1/pollution/detect?incident_id={inc_id}", files=files, headers=h)
    assert r2.status_code == 200
    assert r2.json()["verification_status"] == "unverified"
    r3 = client.get("/api/v1/pollution/detections", headers=h)
    assert r3.status_code == 200

def test_water_quality_alert_and_sensor_events():
    h = auth_header("sci@test.local")
    # create sensor
    s = client.post("/api/v1/sensors", json={"name":"Buoy1","sensor_type":"buoy","latitude":-18.0,"longitude":178.0,"is_sample":True}, headers=h)
    assert s.status_code == 200
    sensor_id = s.json()["id"]
    # out-of-range reading triggers alert
    reading = {"sensor_id":sensor_id,"recorded_at":datetime.now(timezone.utc).isoformat(),"latitude":-18.0,"longitude":178.0,
               "temperature_c":40.0,"ph":7.0,"dissolved_oxygen_mg_l":2.0,"salinity_psu":35.0,"turbidity_ntu":1.0,"is_sample":True,"source":"manual"}
    r = client.post("/api/v1/water-quality", json=reading, headers=h)
    assert r.status_code == 200
    alerts = client.get("/api/v1/alerts", headers=h).json()
    assert any(a["alert_type"] == "water_quality_threshold" for a in alerts)
    # sensor event
    ev = client.post("/api/v1/sensors/events", json={"sensor_id":sensor_id,"event_type":"fault","message":"battery low","severity":"high"}, headers=h)
    assert ev.status_code == 200
    alerts2 = client.get("/api/v1/alerts", headers=h).json()
    assert any(a["alert_type"] == "sensor_health" for a in alerts2)

def test_geo_and_analytics():
    h = auth_header("sci@test.local")
    g = client.get("/api/v1/geo/observations", headers=h)
    assert g.status_code == 200
    assert g.json()["type"] == "FeatureCollection"
    summ = client.get("/api/v1/analytics/summary", headers=h)
    assert summ.status_code == 200
    assert "total_observations" in summ.json()

def test_rbac_viewer_cannot_create():
    h = auth_header("view@test.local")
    payload = {"observation_type":"other","title":"X","observed_at":datetime.now(timezone.utc).isoformat(),"latitude":0,"longitude":0}
    r = client.post("/api/v1/observations", json=payload, headers=h)
    assert r.status_code == 403
