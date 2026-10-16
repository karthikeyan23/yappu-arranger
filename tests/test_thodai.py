from yaappu.thodai import find_thodai
from yaappu.venpaa import parse_venpaa


def test_kural_391_monai_and_ethukai():
    result = parse_venpaa("கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக")
    kinds = {h.tamil: h for h in result.thodai}
    assert any(h.tamil == "மோனை" and h.value == "க" for h in result.thodai)
    assert any(h.tamil == "எதுகை" and h.value == "ற" for h in result.thodai)
    assert find_thodai(result.seers, result.adis)


def test_asai_templates_on_kural_391():
    result = parse_venpaa("கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக")
    templates = {a.glyphs: a.template for a in result.asais}
    assert templates["கற்"] == "தனிக்குறில் ஒற்று"
    assert templates["க"] == "தனிக்குறில்"
    assert "தனிநெடில்" in templates.get("வை", "")
