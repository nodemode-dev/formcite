import os
import sys
import tempfile
from pathlib import Path

import pytest

_ROOT = Path(tempfile.mkdtemp(prefix="formcite-tests-"))
os.environ["FORMCITE_DATA_DIR"] = str(_ROOT / "data")
os.environ["HOME"] = str(_ROOT / "home")
os.environ["PYTHON_KEYRING_BACKEND"] = "keyring.backends.fail.Keyring"
os.environ.pop("FORMCITE_LAUNCH_CODE", None)
(_ROOT / "home").mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ENGINE = "http://127.0.0.1:8330"
VERSION = "2025-06-18"


@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient

    from app.main import app
    with TestClient(app, base_url=ENGINE) as c:
        yield c


@pytest.fixture(scope="session")
def window_headers(client):
    from app.core import window_key
    return {window_key.HEADER: window_key.KEY}


@pytest.fixture(scope="session")
def agent_headers(client):
    from app.core import agent_key
    key = agent_key.read()
    assert key
    return {"Authorization": "Bearer " + key, "mcp-protocol-version": VERSION}


@pytest.fixture()
def mcp(client, agent_headers):
    def call(name: str, arguments: dict, headers: dict | None = None) -> dict:
        body = {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": name, "arguments": arguments}}
        answer = client.post("/mcp", json=body, headers=headers or agent_headers)
        assert answer.status_code == 200, answer.text
        return answer.json()["result"]

    return call
