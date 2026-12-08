from datetime import datetime, timezone
import os, io, json, pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from PIL import Image

# Use isolated sqlite file
os.environ["DATABASE_URL"] = "sqlite+pysqlite:///./test_oceanwatch.db"
os.environ["SECRET_KEY"] = "test-secret"
os.environ["UPLOAD_DIR"] = "./test_uploads"
os.environ["RATE_LIMIT_PER_MINUTE"] = "1000"

from app.main import app
from app.db.session import Base, get_db
from app.models.models import User, ResearchOrganization
from app.core.security import get_password_hash

TEST_DB_URL = "sqlite+pysqlite:///./test_oceanwatch.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    org = ResearchOrganization(name="Test Org", org_type="Research", country="Testland")
    db.add(org); db.flush()
    admin = User(email="admin@test.local", full_name="Admin", hashed_password=get_password_hash("Pass12345!"), role="admin", organization_id=org.id)
    sci = User(email="sci@test.local", full_name="Sci", hashed_password=get_password_hash("Pass12345!"), role="scientist", organization_id=org.id)
    viewer = User(email="view@test.local", full_name="Viewer", hashed_password=get_password_hash("Pass12345!"), role="viewer", organization_id=org.id)
    db.add_all([admin, sci, viewer]); db.commit()
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def auth_header(email, password="Pass12345!"):
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def make_image_bytes(color=(0,120,255)):
    img = Image.new("RGB", (128, 128), color=color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
