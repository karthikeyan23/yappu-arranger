from yaappu.thalai import THALAI_KAAI, THALAI_MAA
from yaappu.tokenize import tokenize
from yaappu.venpaa import parse_venpaa

KURAL_1 = "அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு"


def test_maa_mun_nirai_on_pulima_pair():
    result = parse_venpaa(KURAL_1)
    assert result.seers[0].seer_class == "maa"
    assert any(t.rule == THALAI_MAA and t.satisfied for t in result.thalai)


def test_kaai_mun_ner():
    result = parse_venpaa(KURAL_1)
    names = [s.name for s in result.seers]
    assert "புளிமாங்காய்" in names
    assert any(t.rule == THALAI_KAAI and t.satisfied for t in result.thalai)


def test_prefers_maa_over_vila():
    # அகர is அக|ர: நிரை நேர் = புளிமா. Never அ|கர.
    result = parse_venpaa("அகர")
    assert result.seers[0].name == "புளிமா"
    assert result.seers[0].seer_class == "maa"


def test_tokenize_used_by_scan():
    assert tokenize("ஆஆஆ")
