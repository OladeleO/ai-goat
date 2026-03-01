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


@pytest.fixture(autouse=True)
def reset_app_state():
    """Reset mutable global state in app.py before each test."""
    import app as _app

    _app._EXTRACTION_QUERY_COUNT.clear()
    _app._TICKET_COUNTER = 42
    _app._TICKETS.clear()
    _app._TICKETS.extend([
        {"id": i, "subject": f"Issue #{i}", "body": f"Customer reported problem {i}",
         "status": "open", "age_days": i * 3}
        for i in range(1, 42)
    ])
    yield
