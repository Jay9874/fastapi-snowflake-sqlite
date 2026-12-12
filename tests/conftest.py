from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel

from app.core.config import Settings, get_settings
from app.db.engine import build_engine
from app.db.session import get_session
from app.main import create_app


@pytest.fixture
def test_settings(tmp_path: Path) -> Settings:
    db_file = tmp_path / "test.db"
    return Settings(
        _env_file=None,
        db_backend="sqlite",
        sqlite_url=f"sqlite:///{db_file}",
        app_env="local",
    )


@pytest.fixture
def session(test_settings: Settings) -> Generator[Session]:
    engine = build_engine(test_settings)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as db_session:
        yield db_session
    engine.dispose()


@pytest.fixture
def client(session: Session, test_settings: Settings) -> Generator[TestClient]:
    application = create_app(test_settings)

    def _override_session() -> Generator[Session]:
        yield session

    application.dependency_overrides[get_session] = _override_session
    application.dependency_overrides[get_settings] = lambda: test_settings
    with TestClient(application) as test_client:
        yield test_client
    application.dependency_overrides.clear()
