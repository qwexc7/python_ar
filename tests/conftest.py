import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from database import Base, get_db
from main import app


@pytest.fixture
def client(tmp_path):
    test_database_path = tmp_path / "test_library.db"

    test_database_url = (
        f"sqlite:///{test_database_path}"
    )

    test_engine = create_engine(
        test_database_url,
        connect_args={
            "check_same_thread": False
        }
    )

    testing_session_local = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

    Base.metadata.create_all(
        bind=test_engine
    )

    def override_get_db():
        db = testing_session_local()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = (
        override_get_db
    )

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()

    Base.metadata.drop_all(
        bind=test_engine
    )

    test_engine.dispose()