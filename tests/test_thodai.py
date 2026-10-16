from yaappu.thodai import find_thodai
from yaappu.venpaa import parse_venpaa


def test_kural_391_monai_and_ethukai():
    result = parse_venpaa("கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக")
    assert any(h.tamil == "மோனை" and h.value == "க" and h.kind == "monai" for h in result.thodai)
    seer = next(h for h in result.thodai if h.tamil == "எதுகை" and h.kind == "ethukai" and h.value == "ற")
    adi = next(h for h in result.thodai if h.kind == "adi-ethukai" and h.value == "ற")
    assert seer.seer_indices == [0, 2, 3]
    assert adi.seer_indices == [0, 4]
    assert find_thodai(result.seers, result.adis)


def test_mei_does_not_ethukai_with_uyirmei():
    """ற் and றி share a மெய், but they are not the same எழுத்து."""
    result = parse_venpaa("கற்றதனாலாயபயனென்கொல்வாலறிவன்நற்றாள் தொழாஅரெனின்")
    assert not any(h.tamil == "எதுகை" and h.value == "ற" for h in result.thodai)


def test_kural_3_seer_monai_and_adi_ethukai():
    result = parse_venpaa("மலர்மிசையேகினான்மாணடிசேர்ந்தார்நிலமிசைநீடுவாழ்வார்")
    assert any(
        h.kind == "monai" and h.value == "ம" and h.seer_indices == [0, 2]
        for h in result.thodai
    )
    assert any(
        h.kind == "monai" and h.value == "ந" and h.seer_indices == [4, 5]
        for h in result.thodai
    )
    assert any(
        h.kind == "adi-ethukai" and h.value == "ல" and h.seer_indices == [0, 4]
        for h in result.thodai
    )
    assert not any(h.kind == "adi-monai" for h in result.thodai)


def test_asai_templates_on_kural_391():
    result = parse_venpaa("கற்ககசடறக்கற்பவைகற்றபின்நிற்கஅதற்குத்தக")
    templates = {a.glyphs: a.template for a in result.asais}
    assert templates["கற்"] == "தனிக்குறில் ஒற்று"
    assert templates["க"] == "தனிக்குறில்"
    assert "தனிநெடில்" in templates.get("வை", "")
