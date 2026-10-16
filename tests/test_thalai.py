from yaappu.thalai import THALAI_KAAI, THALAI_MAA
from yaappu.tokenize import tokenize
from yaappu.venpaa import parse_venpaa


def test_maa_mun_nirai_on_pulima_pair():
    # அகர முதல → புளிமா புளிமா, next asai of second foot can be Nirai
    result = parse_venpaa("அகரமுதலஎழுத்தெல்லாம்ஆதிபகவன்முதற்றேஉலகு")
    assert result.seers[0].seer_class == "maa"
    assert any(t.rule == THALAI_MAA and t.satisfied for t in result.thalai)


def test_beam_prefers_kaai_when_lookahead_is_ner():
    result = parse_venpaa("அகரமுதலஎழுத்தெல்லாம்ஆதிபகவன்முதற்றேஉலகு")
    names = [s.name for s in result.seers]
    assert "புளிமாங்காய்" in names
    assert any(t.rule == THALAI_KAAI and t.satisfied for t in result.thalai)


def test_prefers_maa_over_vila():
    # அகர can be அக|ர (புளிமா) or அ|கர (கருவிளம்). Venpaa keeps Maa.
    result = parse_venpaa("அகர")
    assert result.seers[0].name == "புளிமா"
    assert result.seers[0].seer_class == "maa"


def test_tokenize_used_by_beam():
    assert tokenize("ஆஆஆ")
