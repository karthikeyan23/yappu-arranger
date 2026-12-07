from fastapi.testclient import TestClient

from yaappu.api import SAMPLE, SEED_SPACED, app, strip_whitespace

client = TestClient(app)

KURAL_391_NAMES = ["தேமா", "கருவிளம்", "கூவிளம்", "கூவிளம்", "தேமா", "புளிமா", "மலர்"]


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_home_page():
    res = client.get("/")
    assert res.status_code == 200
    assert client.get("/index.html").status_code == 200
    assert "text/html" in res.headers["content-type"]
    for needle in ('href="./alavi.html"', 'href="./alavi.html#tools"', 'href="./ilakkanam.html"', "data-poem", "./ui.js", "./theme.css"):
        assert needle in res.text, needle
    # Old links to "/#p=…" and "/#tools" are sent on to the analyser.
    assert 'location.replace("./alavi.html" + location.hash)' in res.text and "hashchange" in res.text


def test_playground_page():
    res = client.get("/alavi")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    for needle in (
        "யாப்பு அளவி",
        "அளவிடு",
        'id="source"',
        "பாடலைத் தாருங்கள்",
        "yaappu-library",
        "#tools",
        "குறள் 391",
        "இலக்கணம்",
        "Anek+Tamil",
        "./theme.css",
        "./engine/venpaa.js",
        "parseVenpaa(text, { ignoreGaps",
    ):
        assert needle in res.text, needle


def test_theme_and_grammar_pages():
    css = client.get("/theme.css")
    assert css.status_code == 200
    assert css.headers["content-type"].startswith("text/css")
    assert "--poem" in css.text
    js = client.get("/ui.js")
    assert js.status_code == 200
    assert "javascript" in js.headers["content-type"]
    assert "ழ்" in js.text and "YaappuUI" in js.text
    icons = client.get("/icons.js")
    assert icons.status_code == 200
    assert 'id="i-scan-search"' in icons.text and "Lucide" in icons.text
    engine = client.get("/engine/venpaa.js")
    assert engine.status_code == 200
    assert "javascript" in engine.headers["content-type"]
    assert "parseVenpaa" in engine.text
    page = client.get("/ilakkanam")
    assert 'id="twoway"' in page.text
    assert "/theme.css" in page.text
    assert 'id="boot"' in page.text and "/ui.js" in page.text


def test_strip_whitespace_includes_zwsp():
    assert strip_whitespace("கற்​க கச") == "கற்ககச"


def test_parse_endpoint_kural_391():
    res = client.post("/parse", json={"text": SEED_SPACED})
    assert res.status_code == 200
    body = res.json()
    assert [s["name"] for s in body["seers"]] == KURAL_391_NAMES
    assert [a["name"] for a in body["adis"]] == ["அளவடி", "சிந்தடி"]
    assert body["poem"] == "கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக"
    assert "|" not in body["poem"]
    assert body["mode"] == "spaced"
    assert body["paa"]["status"] == "fits"
    assert body["seers"][0]["asais"][0]["glyphs"] == "கற்"
    assert body["seers"][0]["asais"][0]["token_indices"] == [0, 1]
    assert body["notation"].splitlines()[0].replace("|", "") == "கற்க கசடறக் கற்பவை கற்றபின்"
    assert {r["key"] for r in body["reports"]} == {"venpaa", "kalipaa", "vanjipaa", "asiriyappaa"}


def test_newlines_are_adi_hints():
    res = client.post("/parse", json={"text": "கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக"})
    body = res.json()
    assert body["line_hints"] is True
    assert [len(a["seers"]) for a in body["adis"]] == [4, 3]


def test_ignore_gaps_matches_the_continuous_sample():
    gapped = client.post("/parse", json={"text": SEED_SPACED, "ignore_gaps": True}).json()
    tight = client.post("/parse", json={"text": SAMPLE}).json()
    assert gapped["mode"] == "continuous"
    assert [s["name"] for s in gapped["seers"]] == [s["name"] for s in tight["seers"]]


def test_parse_rejects_empty_text():
    assert client.post("/parse", json={"text": ""}).status_code == 422


def test_whitespace_only_text_is_an_empty_result():
    body = client.post("/parse", json={"text": "  \n "}).json()
    assert body["paa"]["status"] == "empty"
    assert body["seers"] == []


def test_grammar_page_is_separate():
    res = client.get("/ilakkanam")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    for needle in ("யாப்பு இலக்கணம்", "மாத்திரை", "தளை", "தொடை", "குற்றியலுகரம்", "இடைவெளி ஊகம்"):
        assert needle in res.text, needle
    home = client.get("/alavi").text
    assert 'href="./ilakkanam.html"' in home
    assert 'id="grammar"' not in home


def test_meter_forces_the_reading():
    kural = "கற்க கசடறக் கற்பவை கற்றபின்\nநிற்க அதற்குத் தக"
    best = client.post("/parse", json={"text": kural}).json()
    assert best["paa"]["meter"] == "venpaa"
    forced = client.post("/parse", json={"text": kural, "meter": "asiriyappaa"}).json()
    assert forced["paa"]["meter"] == "asiriyappaa"
    assert forced["paa"]["status"] != "fits"
    assert client.post("/parse", json={"text": kural, "meter": "sonnet"}).status_code == 422


def test_licences_page_and_footer() -> None:
    page = client.get("/urimangal")
    assert page.status_code == 200
    assert "Apache License 2.0" in page.text and "Lucide" in page.text and "SIL OFL 1.1" in page.text
    assert "github.com/karthikeyan23/yappu-arranger" in page.text
    ui = client.get("/ui.js").text
    assert "site-foot" in ui and "/urimangal" in ui
