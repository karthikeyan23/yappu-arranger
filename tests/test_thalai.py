from yaappu.asai import parse_asais
from yaappu.thalai import THALAI_KAAI, THALAI_MAA, beam_seers
from yaappu.tokenize import tokenize


def test_maa_mun_nirai_and_kaai_mun_ner():
    # 0 1 | 0 1 1 | 1  — புளிமா (maa) then nirai; புளிமாங்காய் (kaai) then ner
    asais = parse_asais(tokenize("அகரமுதலாஆ"))
    # This may not be exact; build bits directly via a known stream.
    from yaappu.models import Asai, Token

    def stream(bits: list[int]) -> list[Asai]:
        out = []
        for i, b in enumerate(bits):
            kind = "ner" if b else "nirai"
            glyph = "ஆ" if b else "அக"
            tok = Token(glyph=glyph, kind="nedil" if b else "kural", index=i)
            out.append(Asai(tokens=[tok], kind=kind))
        return out

    # Prefer 2-asai Maa when next is Nirai: 0,1, 0,1 → புளிமா புளிமா
    result = beam_seers(stream([0, 1, 0, 1, 0]))
    assert result.seers[0].seer_class == "maa"
    assert any(t.rule == THALAI_MAA and t.satisfied for t in result.thalai)


def test_beam_prefers_kaai_when_lookahead_is_ner():
    from yaappu.models import Asai, Token

    def stream(bits: list[int]) -> list[Asai]:
        out = []
        for i, b in enumerate(bits):
            kind = "ner" if b else "nirai"
            tok = Token(glyph="ஆ" if b else "அக", kind="nedil" if b else "kural", index=i)
            out.append(Asai(tokens=[tok], kind=kind))
        return out

    # 0,1,1,1 — legal 3-asai Kaai (0+1+1) with lookahead Ner
    result = beam_seers(stream([0, 1, 1, 1, 0, 1, 0]))
    names = [s.name for s in result.seers]
    assert "புளிமாங்காய்" in names
    assert any(t.rule == THALAI_KAAI for t in result.thalai)


def test_vila_only_when_no_maa_kaai():
    from yaappu.models import Asai, Token

    def stream(bits: list[int]) -> list[Asai]:
        out = []
        for i, b in enumerate(bits):
            kind = "ner" if b else "nirai"
            tok = Token(glyph="அக", kind="kural", index=i)
            out.append(Asai(tokens=[tok], kind=kind))
        return out

    result = beam_seers(stream([0, 0, 0, 0, 0, 0, 0]))
    assert any(s.seer_class in ("vila", "kani") for s in result.seers)
    assert any(v.code == "vila-kani" for v in result.violations)
