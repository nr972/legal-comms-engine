import tempfile
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from api.database import Base
from api.dependencies import get_db
from api.main import app
from api.services.file_service import FileService
from api.services.template_engine import TemplateEngine


@pytest.fixture
def temp_dirs():
    """Create temporary directories for templates and generated files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        templates_dir = Path(tmpdir) / "templates"
        generated_dir = Path(tmpdir) / "generated"
        templates_dir.mkdir()
        generated_dir.mkdir()
        yield templates_dir, generated_dir


@pytest.fixture
def test_db() -> Generator[Session, None, None]:
    """Create an in-memory SQLite database for testing."""
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=test_engine)
    TestSession = sessionmaker(bind=test_engine)
    session = TestSession()
    yield session
    session.close()


@pytest.fixture
def client(test_db: Session) -> Generator[TestClient, None, None]:
    """FastAPI test client with overridden database dependency."""

    def override_get_db():
        try:
            yield test_db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def file_service(temp_dirs) -> FileService:
    templates_dir, generated_dir = temp_dirs
    return FileService(templates_dir=templates_dir, generated_dir=generated_dir)


@pytest.fixture
def template_engine() -> TemplateEngine:
    return TemplateEngine()
