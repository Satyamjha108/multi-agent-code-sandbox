from fastapi.testclient import TestClient

from src.api import app

client = TestClient(app)


def test_health_and_run_endpoint() -> None:
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    resp = client.post("/run", json={"task": "Return True", "require_approval": False})
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] in {"passed", "failed"}
    assert len(body["trace"]) >= 3


def test_stream_endpoint_returns_sse() -> None:
    resp = client.post("/stream", json={"task": "Stream test"})
    assert resp.status_code == 200
    assert "text/event-stream" in resp.headers["content-type"]
    assert "event: complete" in resp.text
