from fastapi.testclient import TestClient

from yaappu.api import SAMPLE, SEED_SPACED, app, strip_whitespace

client = TestClient(app)


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_playground_page():
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "யாப்பு அளவி" in res.text
    assert "அளவிடு" in res.text
    assert 'id="source"' in res.text
    assert 'id="continuous"' in res.text
    assert SEED_SPACED in res.text
    assert "இன்னும் அளவீடு இல்லை" in res.text
    assert "இறுதிப் பாடல்" in res.text
    assert "அசை · மாத்திரை" in res.text
    assert "Noto Sans Tamil" in res.text


def test_strip_whitespace_includes_zwsp():
    assert strip_whitespace("கற்\u200bக கச") == "கற்ககச"


def test_parse_endpoint_kural_391():
    res = client.post("/parse", json={"text": SAMPLE})
    assert res.status_code == 200
    body = res.json()
    assert [s["name"] for s in body["seers"]] == [
        "தேமா",
        "புளிமாங்காய்",
        "தேமாங்காய்",
        "தேமாங்காய்",
        "தேமா",
        "புளிமா",
        "மலர்",
    ]
    assert [a["name"] for a in body["adis"]] == ["அளவடி", "சிந்தடி"]
    assert body["poem"] == "கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக"
    assert "|" not in body["poem"]
    assert body["seers"][0]["asais"][0]["glyphs"] == "கற்"
    assert body["seers"][0]["asais"][0]["token_indices"] == [0, 1]
    assert body["notation"].splitlines()[0].replace("|", "") == "கற்க கசடறக் கற்பவை கற்றபின்"


def test_parse_strips_spaced_seed():
    spaced = client.post("/parse", json={"text": SEED_SPACED}).json()
    tight = client.post("/parse", json={"text": SAMPLE}).json()
    assert [s["name"] for s in spaced["seers"]] == [s["name"] for s in tight["seers"]]
