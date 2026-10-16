from fastapi.testclient import TestClient

from yaappu.api import SAMPLE, app

client = TestClient(app)


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_playground_page():
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "யாப்பு" in res.text


def test_parse_endpoint_kural_1():
    res = client.post("/parse", json={"text": SAMPLE})
    assert res.status_code == 200
    body = res.json()
    assert [s["name"] for s in body["seers"]][-1] == "மலர்"
    assert len(body["adis"]) == 2
    assert body["notation"]
