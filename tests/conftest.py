import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT_DIR / "services" / "llm-api"))
from app import app  # noqa: E402


@pytest.fixture()
def client():
    return TestClient(app)


@pytest.fixture()
def api_key():
    return "sk-aigoat-super-secret-1234"


@pytest.fixture()
def admin_password():
    return "admin123"
