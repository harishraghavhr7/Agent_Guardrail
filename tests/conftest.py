import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.database import Base, get_db
from app.database.models import AuditLogDB
from app.database.confidential_access_model import ConfidentialAccessLogDB
from app.database.hitl_model import HITLRequestDB
from app.main import app

from sqlalchemy.pool import StaticPool

# Create in-memory SQLite database for testing
DATABASE_URL = "sqlite://"
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(name="db")
def fixture_db():
    print("DEBUG: Tables in metadata:", list(Base.metadata.tables.keys()))
    # Bind engine and create all tables
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(name="client")
def fixture_client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    # Override get_db in FastAPI
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
